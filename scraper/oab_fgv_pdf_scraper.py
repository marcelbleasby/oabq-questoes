"""
Extrator nativo de cadernos de prova oficiais da 1ª Fase da OAB / Banca FGV (PDF em duas colunas).

Suporta URLs oficiais (ex: https://s.oab.org.br/arquivos/2026/09/7d502f11-d906-4378-bd43-27e0c854b981.pdf)
ou arquivos locais (.pdf), respeitando:
  - Diagramação em 2 colunas por página da FGV
  - Remoção automática do Questionário de Percepção (10 itens finais)
  - Classificação automática nas 20 disciplinas pela posição da questão (1 a 80, Tipo 1 Branca)
  - Pareamento opcional com gabarito oficial (PDF, arquivo texto ou string "1A,2B,...")
"""
import io
import os
import re
import sys
from typing import Optional
import requests
import pdfplumber

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scraper.base_scraper import BaseScraper
from edital_oab import TOPICOS_EDITAL_OAB, get_area_por_numero_questao


class OabFgvPdfScraper(BaseScraper):
    """Parser especializado nos cadernos de prova de 1ª Fase da OAB (FGV)."""

    SOURCE_NAME = "FGV — Prova Oficial OAB"

    def _carregar_bytes(self, url_or_path: str) -> Optional[bytes]:
        if url_or_path.startswith("http://") or url_or_path.startswith("https://"):
            print(f"📥 Baixando PDF oficial da OAB/FGV: {url_or_path}...")
            resp = self.session.get(url_or_path, timeout=40)
            resp.raise_for_status()
            return resp.content
        if os.path.exists(url_or_path):
            print(f"📂 Lendo PDF local da prova OAB/FGV: {url_or_path}...")
            with open(url_or_path, "rb") as f:
                return f.read()
        print(f"❌ Caminho ou URL não encontrado: {url_or_path}")
        return None

    def _detectar_metadados_capa(self, pdf: pdfplumber.PDF) -> tuple[str, int]:
        capa = (pdf.pages[0].extract_text() or "") if pdf.pages else ""
        match_exame = re.search(r"(\d+)\s*[ºoO°]\s*EXAME DE ORDEM UNIFICADO", capa, re.IGNORECASE)
        num_exame = match_exame.group(1) if match_exame else ""
        match_tipo = re.search(r"TIPO\s*(\d+)\s*[–-]\s*([A-ZÇÃÕÁÉÍÓÚ]+)", capa, re.IGNORECASE)
        tipo_str = f" (Tipo {match_tipo.group(1)} – {match_tipo.group(2).title()})" if match_tipo else ""
        fonte = f"FGV — {num_exame}º Exame de Ordem Unificado{tipo_str}" if num_exame else self.SOURCE_NAME
        ano = 2026
        return fonte, ano

    def _extrair_colunas(self, pdf: pdfplumber.PDF) -> str:
        blocos = []
        for idx, page in enumerate(pdf.pages):
            # Páginas 1 e 2 nos cadernos da FGV são capa e folha em branco
            if idx == 0:
                texto_p1 = page.extract_text() or ""
                if "INFORMAÇÕES GERAIS" in texto_p1 or "SUA PROVA" in texto_p1:
                    continue
            w, h = page.width, page.height
            left = page.crop((0, 32, w * 0.5, h - 28)).extract_text() or ""
            right = page.crop((w * 0.5, 32, w, h - 28)).extract_text() or ""
            if left.strip():
                blocos.append(left)
            if right.strip():
                blocos.append(right)
        return "\n".join(blocos)

    def _limpar_cabecalhos(self, texto: str) -> str:
        # Cortar antes do Questionário de Percepção sobre a Prova
        marcador = re.search(r"Question[áa]rio de percep[çc][ãa]o sobre a prova", texto, re.IGNORECASE)
        if marcador:
            texto = texto[:marcador.start()]

        linhas_limpas = []
        for linha in texto.splitlines():
            s = linha.strip()
            if not s:
                linhas_limpas.append("")
                continue
            if re.match(r"^\d+\s*[ºoO°]\s*EXAME DE ORDEM UNIFICADO$", s, re.IGNORECASE):
                continue
            if re.match(r"^Tipo\s+\w+$", s, re.IGNORECASE):
                continue
            if re.match(r"^[–-]\s*P[áa]gina\s+\d+$", s, re.IGNORECASE):
                continue
            if re.match(r"^Tipo\s+\w+\s*[–-]\s*P[áa]gina\s+\d+$", s, re.IGNORECASE):
                continue
            linhas_limpas.append(s)
        return "\n".join(linhas_limpas)

    def _parsear_gabarito(self, gabarito_input: Optional[str]) -> dict[int, str]:
        """
        Aceita:
          - String direta: "1B,2B,3D,..." ou "1-B 2-B 3-D"
          - Caminho/URL de PDF ou TXT de gabarito preliminar/definitivo da FGV (Tipo 1 - Branca)
        """
        if not gabarito_input:
            return {}

        texto = gabarito_input.strip()
        if texto.startswith("http://") or texto.startswith("https://") or os.path.exists(texto):
            if texto.lower().endswith(".pdf") or texto.startswith("http"):
                raw_bytes = self._carregar_bytes(texto)
                if not raw_bytes:
                    return {}
                with pdfplumber.open(io.BytesIO(raw_bytes)) as pdf:
                    paginas = [p.extract_text() or "" for p in pdf.pages]
                # Prioriza página da Prova Tipo 1 - Branca se houver múltiplos tipos
                escolhidos = [t for t in paginas if re.search(r"TIPO\s*1|BRANCA", t, re.IGNORECASE)]
                texto = "\n".join(escolhidos if escolhidos else paginas)
            else:
                with open(texto, "r", encoding="utf-8") as f:
                    texto = f.read()

        gab: dict[int, str] = {}
        # Formato em pares "1 B" / "1-B" / "1:B"
        for num_s, letra in re.findall(r"\b(\d{1,2})\s*[-:=.)]?\s*([A-D*])\b", texto.upper()):
            n = int(num_s)
            if 1 <= n <= 80 and n not in gab and letra in ("A", "B", "C", "D"):
                gab[n] = letra

        # Formato tabelado da FGV (linhas de números seguidas de linhas de letras)
        if len(gab) < 20:
            linhas = [l.strip() for l in texto.splitlines() if l.strip()]
            for i in range(len(linhas) - 1):
                nums = [int(x) for x in re.findall(r"\b(\d{1,2})\b", linhas[i]) if 1 <= int(x) <= 80]
                letras = re.findall(r"\b([A-D*])\b", linhas[i + 1].upper())
                if len(nums) >= 10 and len(nums) == len(letras):
                    for n, l in zip(nums, letras):
                        if l in ("A", "B", "C", "D"):
                            gab[n] = l
        return gab

    def _inferir_topico_da_area(self, area: str, enunciado: str) -> str:
        candidatos = [t for t in TOPICOS_EDITAL_OAB if t["area"] == area]
        if not candidatos:
            return area
        texto_lower = enunciado.lower()
        melhor_nome = candidatos[0]["nome"]
        melhor_score = -1
        for cand in candidatos:
            palavras = re.findall(r"[a-záàâãéêíóôõúç]{5,}", (cand["nome"] + " " + cand["descricao"]).lower())
            score = sum(1 for p in set(palavras) if p in texto_lower)
            if score > melhor_score:
                melhor_score = score
                melhor_nome = cand["nome"]
        return melhor_nome

    def _reconstruir_paragrafos(self, linhas: list[str]) -> str:
        paragrafos = []
        atual = []
        for linha in linhas:
            if not linha:
                if atual:
                    paragrafos.append(" ".join(atual))
                    atual = []
                continue
            # Corrige hifenização de quebra de linha (ex: "tornando-\nse" -> "tornando-se")
            if atual and atual[-1].endswith("-") and linha and linha[0].islower():
                atual[-1] = atual[-1] + linha
            else:
                atual.append(linha)
            # Se a linha encerra frase com ponto final e tem tamanho menor que a largura cheia da coluna (~68 chars), inicia novo parágrafo
            if linha.endswith((".", ":", "?”", ".”", ")")) and len(linha) < 68:
                paragrafos.append(" ".join(atual))
                atual = []
        if atual:
            paragrafos.append(" ".join(atual))
        return "\n\n".join(p.strip() for p in paragrafos if p.strip())

    def scrape(
        self,
        topico: str,
        max_questoes: int = 80,
        gabarito: Optional[str] = None,
    ) -> list[dict]:
        """
        `topico` recebe a URL ou caminho local do PDF da prova FGV/OAB.
        """
        url_or_path = (topico or "").strip()
        if not url_or_path:
            print("❌ Informe a URL ou caminho local do PDF da prova FGV em --topico.")
            return []

        pdf_bytes = self._carregar_bytes(url_or_path)
        if not pdf_bytes:
            return []

        mapa_gabarito = self._parsear_gabarito(gabarito)
        if mapa_gabarito:
            print(f"   ✅ Gabarito carregado para {len(mapa_gabarito)} questões.")

        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            fonte, ano = self._detectar_metadados_capa(pdf)
            texto_bruto = self._extrair_colunas(pdf)

        texto_limpo = self._limpar_cabecalhos(texto_bruto)
        padrao_q = re.compile(r"(?m)^(\d{1,2})\s*$")
        matches = list(padrao_q.finditer(texto_limpo))

        questoes = []
        vistos = set()

        for idx, m in enumerate(matches):
            num_q = int(m.group(1))
            if not (1 <= num_q <= 80) or num_q in vistos:
                continue
            start = m.end()
            end = matches[idx + 1].start() if idx + 1 < len(matches) else len(texto_limpo)
            bloco = texto_limpo[start:end].strip()

            # Separar enunciado e alternativas (A) (B) (C) (D)
            partes_alt = re.split(r"(?m)^\(([A-D])\)\s+", bloco)
            if len(partes_alt) < 9:
                continue

            enunciado_bruto = partes_alt[0].strip()
            enunciado = self._reconstruir_paragrafos(enunciado_bruto.splitlines())

            letra_correta = mapa_gabarito.get(num_q, "")
            alternativas = []
            for j in range(1, len(partes_alt), 2):
                letra = partes_alt[j].upper()
                if letra not in ("A", "B", "C", "D"):
                    continue
                linhas_alt = [l.strip() for l in partes_alt[j + 1].splitlines() if l.strip()]
                texto_alt = " ".join(linhas_alt)
                texto_alt = re.sub(r"-\s+([a-záàâãéêíóôõúç])", r"-\1", texto_alt)
                alternativas.append({
                    "letra": letra,
                    "texto": texto_alt,
                    "is_correta": (letra == letra_correta) if letra_correta else False,
                })

            if len(alternativas) != 4:
                continue

            vistos.add(num_q)
            area = get_area_por_numero_questao(num_q)
            topico_inferido = self._inferir_topico_da_area(area, enunciado)
            url_origem = url_or_path if url_or_path.startswith("http") else f"file://{os.path.abspath(url_or_path)}"

            questoes.append({
                "numero_prova": num_q,
                "vinheta": f"Questão {num_q:02d} — {fonte}",
                "enunciado": enunciado,
                "area": area,
                "nivel": "medio",
                "fonte": fonte,
                "ano": ano,
                "comentario": None,
                "url_origem": url_origem,
                "topicos": [topico_inferido],
                "alternativas": alternativas,
                "referencias": [
                    {"titulo": fonte, "autores": f"Questão {num_q:02d} ({area})", "url": url_origem}
                ],
            })

            if len(questoes) >= max_questoes:
                break

        print(f"📄 Extraídas {len(questoes)} questões oficiais de '{fonte}'.")
        return questoes
