"""
Scraper/Parser de PDFs públicos do site questoesmed.webnode.page
Foco: Semiologia Cardiovascular (e outros tópicos disponíveis)

Fonte: questoesmed.webnode.page/semiologia/
Referência bibliográfica: Porto & Porto — Semiologia Médica.

PDFs disponíveis:
  - Semiologia Cardiovascular (15 questões)
  - Semiologia Pulmonar      (15 questões)
  - Semiologia do Abdome     (17 questões)
  - Semiologia Neurológica   (30 questões)
  - Semiologia Psiquiátrica  (35 questões)
  - Semiologia do Aparelho Locomotor (16 questões)
"""
import re
import io
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import requests
import pdfplumber
from scraper.base_scraper import BaseScraper


# Mapeamento de PDFs públicos disponíveis no site
PDF_SOURCES = {
    "cardiovascular": {
        "url": "https://b22078a53b.cbaul-cdnwnd.com/cf4b5e5abea3c8656705f0198d1bacb9/200000007-c4a2bc59d1/Quest%C3%B5es%20de%20Semiologia%20Cardiovascular%20-%20LOGM.pdf?ph=b22078a53b",
        "topico": "Semiologia Cardiovascular",
        "pagina_fonte": "https://questoesmed.webnode.page/semiologia/",
    },
    "pulmonar": {
        "url": "https://b22078a53b.cbaul-cdnwnd.com/cf4b5e5abea3c8656705f0198d1bacb9/200000008-e7736e86cd/Quest%C3%B5es%20de%20Semiologia%20Pulmonar%20-%20LOGM.pdf?ph=b22078a53b",
        "topico": "Semiologia Pulmonar",
        "pagina_fonte": "https://questoesmed.webnode.page/semiologia/",
    },
    "abdome": {
        "url": "https://b22078a53b.cbaul-cdnwnd.com/cf4b5e5abea3c8656705f0198d1bacb9/200000005-4a63e4b5ed/Quest%C3%B5es%20de%20Semiologia%20do%20Abdome%20-%20LOGM.pdf?ph=b22078a53b",
        "topico": "Semiologia Abdominal",
        "pagina_fonte": "https://questoesmed.webnode.page/semiologia/",
    },
    "neurologica": {
        "url": "https://b22078a53b.cbaul-cdnwnd.com/cf4b5e5abea3c8656705f0198d1bacb9/200000015-32ebd33e4d/Quest%C3%B5es%20de%20Semiologia%20Neurol%C3%B3gica%20-%20LOGM-9.pdf?ph=b22078a53b",
        "topico": "Semiologia Neurológica",
        "pagina_fonte": "https://questoesmed.webnode.page/semiologia/",
    },
}

# Tópico padrão para foco inicial
TOPICO_FOCO = "cardiovascular"


class QuestoesMedPdfScraper(BaseScraper):
    """
    Parser de PDFs do site questoesmed.webnode.page.
    Extrai questões de múltipla escolha + gabarito de PDFs públicos.
    """
    SOURCE_NAME = "Documento OAB/FGV (PDF)"
    REFERENCIA = {
        "titulo": "Prova / Material OAB (FGV)",
        "autores": "FGV / CFOAB",
        "url": "https://oab.fgv.br",
    }
    HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/121.0.0.0 Safari/537.36"
        ),
    }

    def scrape(self, topico: str = TOPICO_FOCO, max_questoes: int = 100) -> list[dict]:
        topic_key = topico.lower().strip()
        if topic_key not in PDF_SOURCES:
            # Tenta match parcial
            matches = [k for k in PDF_SOURCES if topic_key in k]
            if not matches:
                print(f"  Tópico '{topico}' não encontrado. Disponíveis: {list(PDF_SOURCES.keys())}")
                return []
            topic_key = matches[0]

        source = PDF_SOURCES[topic_key]
        print(f"📥 Baixando PDF: {source['topico']}...")
        pdf_bytes = self._download_pdf(source["url"])
        if not pdf_bytes:
            return []

        print(f" Extraindo texto do PDF...")
        texto = self._extrair_texto(pdf_bytes)
        if not texto:
            print(" Não foi possível extrair texto do PDF.")
            return []

        print(f"🧩 Parseando questões...")
        questoes = self._parsear_questoes(texto, source)
        print(f" {len(questoes)} questão(ões) extraída(s) de '{source['topico']}'.")
        return questoes[:max_questoes]

    # ── Download ──────────────────────────────────────────────────────────────

    def _download_pdf(self, url: str) -> bytes | None:
        try:
            resp = requests.get(url, headers=self.HEADERS, timeout=30)
            resp.raise_for_status()
            print(f"    PDF baixado ({len(resp.content) // 1024} KB)")
            return resp.content
        except Exception as e:
            print(f"    Erro ao baixar PDF: {e}")
            return None

    # ── Extração de texto ─────────────────────────────────────────────────────

    def _extrair_texto(self, pdf_bytes: bytes) -> str:
        try:
            with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
                paginas = []
                for page in pdf.pages:
                    t = page.extract_text()
                    if t:
                        paginas.append(t)
                return "\n".join(paginas)
        except Exception as e:
            print(f"    Erro ao extrair texto: {e}")
            return ""

    # ── Parser principal ──────────────────────────────────────────────────────

    def _parsear_questoes(self, texto: str, source: dict) -> list[dict]:
        """
        Extrai questões de múltipla escolha do texto do PDF.
        Estrutura esperada:
          N. Enunciado da questão...
          a) texto da alternativa A
          b) texto
          ...
          GABARITO:
          1D; 2B; 3D; ...
        """
        # Extrai gabarito primeiro
        gabarito = self._extrair_gabarito(texto)
        print(f"    Gabarito encontrado: {gabarito}")

        # Divide o texto em blocos de questão
        # Padrão: número seguido de ponto no início de linha
        blocos = re.split(r"(?=^\d{1,2}\.\s)", texto, flags=re.MULTILINE)

        questoes = []
        for bloco in blocos:
            bloco = bloco.strip()
            if not bloco:
                continue
            # Verifica se começa com "número. "
            if not re.match(r"^\d{1,2}\.\s", bloco):
                continue
            # Ignora o bloco de gabarito
            if "GABARITO" in bloco.upper():
                continue

            q = self._parsear_bloco(bloco, gabarito, source)
            if q:
                questoes.append(q)

        return questoes

    def _parsear_bloco(self, bloco: str, gabarito: dict, source: dict) -> dict | None:
        """
        Parseia um bloco de texto correspondente a uma única questão.
        Retorna None para questões discursivas (sem alternativas a-e).
        Suporta alternativas em linhas separadas E inline na mesma linha.
        """
        # Pré-processa: expande alternativas inline ("a) texto b) texto c) ...")
        bloco = self._expandir_alternativas_inline(bloco)
        linhas = bloco.strip().split("\n")
        if not linhas:
            return None

        # Extrai número da questão (ex: "3. Sobre pulsos...")
        primeira = linhas[0].strip()
        match_num = re.match(r"^(\d{1,2})\.\s*(.+)", primeira)
        if not match_num:
            return None

        num_questao = int(match_num.group(1))
        inicio_enunciado = match_num.group(2)

        # Junta linhas até encontrar a primeira alternativa (a))
        enunciado_linhas = [inicio_enunciado]
        i = 1
        while i < len(linhas):
            linha = linhas[i].strip()
            if re.match(r"^[a-e]\)", linha):
                break
            # Remove rodapé do PDF
            if "questoesmed.webnode" in linha.lower() or "Luis Otávio" in linha or "ATM21" in linha:
                i += 1
                continue
            if linha:
                enunciado_linhas.append(linha)
            i += 1

        enunciado = " ".join(enunciado_linhas).strip()

        # Extrai alternativas a) b) c) d) e)
        alternativas_raw = []
        alt_buffer = []
        alt_letra = None

        while i < len(linhas):
            linha = linhas[i].strip()
            # Remove rodapé
            if "questoesmed.webnode" in linha.lower() or "Luis Otávio" in linha:
                i += 1
                continue

            match_alt = re.match(r"^([a-e])\)\s*(.+)", linha)
            if match_alt:
                if alt_letra:
                    alternativas_raw.append((alt_letra, " ".join(alt_buffer).strip()))
                alt_letra = match_alt.group(1).upper()
                alt_buffer = [match_alt.group(2)]
            elif alt_letra and linha:
                # Continuação da alternativa anterior
                alt_buffer.append(linha)

            i += 1

        if alt_letra and alt_buffer:
            alternativas_raw.append((alt_letra, " ".join(alt_buffer).strip()))

        # Questão discursiva ou sem alternativas suficientes — pular
        if len(alternativas_raw) < 2:
            print(f"   ⏭  Q{num_questao}: discursiva ou sem alternativas — pulando")
            return None

        # Identifica alternativa correta pelo gabarito
        letra_correta = gabarito.get(num_questao, "").upper()
        if not letra_correta:
            print(f"     Q{num_questao}: gabarito não encontrado")

        alternativas = [
            {
                "letra": letra,
                "texto": texto_alt,
                "is_correta": letra == letra_correta,
            }
            for letra, texto_alt in alternativas_raw
        ]

        # Verifica se pelo menos uma está marcada como correta
        if letra_correta and not any(a["is_correta"] for a in alternativas):
            print(f"     Q{num_questao}: letra correta '{letra_correta}' não encontrada nas alternativas {[a['letra'] for a in alternativas]}")

        return {
            "enunciado": enunciado,
            "vinheta": None,
            "area": source.get("area", "Ética e Estatuto da OAB"),
            "nivel": "medio",
            "fonte": self.SOURCE_NAME,
            "ano": None,
            "comentario": None,
            "url_origem": source["pagina_fonte"],
            "topicos": [source["topico"]],
            "alternativas": alternativas,
            "referencias": [
                {**self.REFERENCIA}
            ],
        }

    def _expandir_alternativas_inline(self, bloco: str) -> str:
        """
        Quando alternativas aparecem na mesma linha (ex: "a) apenas I. b) apenas II."),
        divide cada alternativa em sua própria linha para facilitar o parsing.
        """
        linhas = bloco.split("\n")
        novas_linhas = []
        for linha in linhas:
            # Se a linha contém mais de uma alternativa (ex: "a) texto b) texto")
            if re.search(r"[a-e]\).*[a-e]\)", linha):
                # Divide antes de cada "letra)" precedida de espaço ou pontuação
                partes = re.split(r"(?<=[.!\s])(?=[a-e]\))", linha)
                novas_linhas.extend(p.strip() for p in partes if p.strip())
            else:
                novas_linhas.append(linha)
        return "\n".join(novas_linhas)

    # ── Extração do gabarito ──────────────────────────────────────────────────

    def _extrair_gabarito(self, texto: str) -> dict[int, str]:
        """
        Extrai o gabarito no formato: 1D; 2B; 3D; 4B; 6C; ...
        Retorna dict {numero_questao: letra_correta}
        """
        gabarito = {}

        # Localiza bloco GABARITO
        match_bloco = re.search(r"GABARITO\s*:?\s*\n?(.*?)(?:\n\n|\Z)", texto, re.DOTALL | re.IGNORECASE)
        if not match_bloco:
            print("     Bloco GABARITO não encontrado no texto.")
            return gabarito

        bloco_gabarito = match_bloco.group(1)

        # Parseia pares como "1D", "2B", "10D" — ignora textos longos (questões discursivas)
        for match in re.finditer(r"\b(\d{1,2})([A-Ea-e])\b", bloco_gabarito):
            num = int(match.group(1))
            letra = match.group(2).upper()
            gabarito[num] = letra

        return gabarito


def listar_topicos():
    """Lista os tópicos de PDFs disponíveis."""
    print("📚 Tópicos disponíveis para scraping:")
    for key, val in PDF_SOURCES.items():
        print(f"   --topico {key:15s}  →  {val['topico']}")
