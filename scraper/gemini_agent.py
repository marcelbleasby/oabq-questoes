import os
import sys
import json
import time
import random
from typing import Optional
from google import genai
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from edital_oab import (
    EDITAL_INFO,
    get_area_por_topico,
    get_descricao_topico,
    get_exemplo_fgv_por_area,
)

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
FALLBACK_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash",
    "gemini-3.5-flash",
    "gemini-3.1-flash-lite",
    "gemini-flash-latest",
]

DIRETRIZES_NIVEL = {
    "facil": (
        "NÍVEL FÁCIL (Padrão FGV/OAB): Situação-problema objetiva cobrando aplicação direta de texto expresso de lei, "
        "Constituição, Estatuto/Código de Ética da OAB ou súmula amplamente consolidada, com distratores plausíveis mas diretos."
    ),
    "medio": (
        "NÍVEL MÉDIO (Padrão FGV/OAB): Situação-problema típica do 47º/48º Exame da OAB/FGV, articulando regra geral e exceção legal, "
        "prazos, competência, legitimidade ou entendimento pacificado dos Tribunais Superiores (STF, STJ, TST, TSE)."
    ),
    "dificil": (
        "NÍVEL DIFÍCIL (Padrão FGV/OAB): Caso prático denso, exigindo atenção a detalhes normativos, alterações legislativas "
        "vigentes até o Edital do 48º Exame (21/09/2026), distinções finas de jurisprudência vinculante dos Tribunais Superiores, "
        "interdisciplinaridade sutil (item 3.4.1 do Edital) e distratores simétricos altamente plausíveis."
    ),
}


class GeminiAgent:
    """
    Agente gerador e revisor de questões inéditas da 1ª Fase da OAB calibrado com a prova real
    do 47º Exame de Ordem Unificado e o Edital do 48º Exame (Banca FGV — 4 alternativas A, B, C e D).
    """

    def __init__(self, model_name: str = DEFAULT_MODEL, revisar_banca: bool = True):
        if not API_KEY:
            raise ValueError("GEMINI_API_KEY não encontrada no arquivo .env!")
        self.client = genai.Client(
            api_key=API_KEY,
            http_options=genai.types.HttpOptions(timeout=45000),
        )
        self.model_name = model_name
        self.revisar_banca = revisar_banca

    def _chamar_gemini_json(self, prompt: str, temperature: float = 0.7) -> Optional[list | dict]:
        modelos_tentativa = [self.model_name] + [m for m in FALLBACK_MODELS if m != self.model_name]
        ultimo_erro = None

        for modelo_atual in modelos_tentativa:
            try:
                response = self.client.models.generate_content(
                    model=modelo_atual,
                    contents=prompt,
                    config=genai.types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=temperature,
                    ),
                )
                raw_text = (response.text or "").strip() if response else ""
                if not raw_text:
                    ultimo_erro = ValueError(f"Resposta vazia do modelo {modelo_atual}")
                    continue
                return json.loads(raw_text)
            except json.JSONDecodeError as e:
                print(f"   ⚠️ JSON inválido de '{modelo_atual}': {e}. Tentando próximo modelo...")
                ultimo_erro = e
                continue
            except Exception as err:
                ultimo_erro = err
                err_str = str(err)
                if any(
                    code in err_str
                    for code in (
                        "503", "504", "429", "404",
                        "UNAVAILABLE", "DEADLINE_EXCEEDED",
                        "RESOURCE_EXHAUSTED", "NOT_FOUND",
                        "timeout", "timed out",
                    )
                ):
                    print(f"   ⚠️ Modelo '{modelo_atual}' indisponível/ocupado ({err_str[:75]}). Tentando fallback...")
                    if "429" in err_str or "RESOURCE_EXHAUSTED" in err_str:
                        time.sleep(3)
                    continue
                break

        print(f"❌ Erro na API do Gemini: {ultimo_erro}")
        return None

    def _normalizar_questao(self, raw: dict, topico: str, area_padrao: str, nivel: str) -> Optional[dict]:
        enunciado = (raw.get("enunciado") or "").strip()
        if not enunciado:
            return None

        alts_raw = raw.get("alternativas") or []
        letras_validas = ["A", "B", "C", "D"]
        alts_limpas = []

        for alt in alts_raw:
            if len(alts_limpas) >= 4:
                break
            texto = (alt.get("texto") or "").strip()
            for prefix in ("(A) ", "(B) ", "(C) ", "(D) ", "A) ", "B) ", "C) ", "D) "):
                if texto.startswith(prefix):
                    texto = texto[len(prefix):].strip()
                    break
            if not texto:
                continue
            is_correta = bool(alt.get("is_correta", alt.get("correta", False)))
            alts_limpas.append({
                "texto": texto,
                "is_correta": is_correta,
            })

        if len(alts_limpas) != 4:
            return None

        corretas = [a for a in alts_limpas if a["is_correta"]]
        if len(corretas) != 1:
            return None

        # Embaralha em Python para garantir distribuição uniforme 25%/25%/25%/25% sem distorcer os distratores no LLM!
        random.shuffle(alts_limpas)
        letra_final_correta = "A"
        for idx, alt in enumerate(alts_limpas):
            alt["letra"] = letras_validas[idx]
            if alt["is_correta"]:
                letra_final_correta = alt["letra"]

        comentario = (raw.get("comentario") or "").strip()
        # Remove menção eventual a letra antiga no início e prefixa o gabarito final exato
        import re as _re
        comentario = _re.sub(
            r"^(?:O\s+gabarito\s+(?:correto\s+|oficial\s+)?(?:é|está\s+na)\s+(?:a\s+)?(?:alternativa|letra|opção)\s+[A-D][.,:\s-]*|A\s+(?:alternativa|opção|letra)\s+[A-D]\s+(?:está|é\s+a)\s+correta[.,:\s-]*|Gabarito:\s*(?:Letra\s+)?[A-D][.,:\s-]*)",
            "",
            comentario,
            flags=_re.IGNORECASE,
        ).strip()
        # Remove referências a letras no corpo, ex: "(alternativa B)": viram falsas após o embaralhamento
        comentario = _re.sub(
            r"\s*\((?:alternativa|letra|op[çc][ãa]o)\s+[A-D]\)",
            "",
            comentario,
            flags=_re.IGNORECASE,
        )
        if comentario:
            comentario = f"Gabarito: Letra {letra_final_correta}. " + comentario[0].upper() + comentario[1:]

        topicos = [topico] if topico else (raw.get("topicos") or [])

        return {
            "vinheta": (raw.get("vinheta") or "").strip() or None,
            "enunciado": enunciado,
            "nivel": nivel.lower(),
            "area": (raw.get("area") or area_padrao).strip(),
            "fonte": (raw.get("fonte") or f"Inédita — Padrão FGV / {EDITAL_INFO['exame']}").strip(),
            "ano": int(raw.get("ano") or 2026),
            "alternativas": [
                {"letra": a["letra"], "texto": a["texto"], "is_correta": a["is_correta"]}
                for a in alts_limpas
            ],
            "topicos": topicos,
            "comentario": comentario,
            "referencias": raw.get("referencias") or [],
        }

    def _revisar_como_banca_fgv(self, questoes: list[dict]) -> list[dict]:
        """
        Segunda passagem (Banca Recursal FGV): audita e corrige eventuais brechas de anulação
        (omissão de premissa fática no enunciado, súmula/artigo incompatível ou mais de 1 opção verdadeira).
        """
        if not questoes:
            return questoes

        prompt_revisao = f"""
Você é a Banca Recursal Sênior da FGV do {EDITAL_INFO['exame']} da OAB.
Audite rigorosamente cada questão abaixo procurando QUALQUER brecha que levaria à ANULAÇÃO em recurso administrativo:

CHECKLIST OBRIGATÓRIO DE AUDITORIA JURÍDICA:
1. EXATAMENTE 1 VERDADEIRA E 3 FALSAS: Verifique se NENHUMA das 3 alternativas com "is_correta": false contém uma afirmação verdadeira! Se houver duas alternativas verdadeiras, reescreva o distrator para conter um erro jurídico típico da FGV.
2. FECHAMENTO FÁTICO DO ENUNCIADO: Se a resposta depender da existência/omissão de cláusula contratual, caráter efetivo vs. temporário do cargo público, trânsito em julgado ou prazo, explicite no enunciado (sem entregar a resposta no enunciado).
3. EXATIDÃO DO ARTIGO E DA REGRA LEGAL: Confira prazos, quóruns, percentuais e números de artigos (ex: não confundir incompatibilidade definitiva/cancelamento com temporária/licenciamento ou com impedimento parcial; conferir jurisprudência vinculante do STF/STJ/TST/TSE).
4. COMENTÁRIO SEM CITAR LETRAS A/B/C/D: No campo "comentario", explique diretamente a tese jurídica correta e por que as teses concorrentes são falsas, SEM citar "alternativa A/B/C/D" (pois as alternativas serão embaralhadas depois).

QUESTÕES PARA AUDITAR E RETORNAR CORRIGIDAS (retorne APENAS o array JSON válido no mesmo formato):
{json.dumps(questoes, ensure_ascii=False)}
"""
        revisadas = self._chamar_gemini_json(prompt_revisao, temperature=0.2)
        if not revisadas:
            return questoes
        if isinstance(revisadas, dict):
            revisadas = [revisadas]
        return revisadas

    def scrape(
        self,
        topico: str,
        max_questoes: int = 5,
        nivel: str = "medio",
        area: Optional[str] = None,
        ementa: Optional[str] = None,
        evitar_subtemas: Optional[list[str]] = None,
    ) -> list[dict]:
        """
        Gera questões inéditas de múltipla escolha (A, B, C, D) sobre o tópico do Edital da OAB
        seguindo fielmente a prova real do 47º Exame da FGV + revisão anti-anulação da Banca Recursal.
        """
        nivel = (nivel or "medio").lower()
        area_resolvida = area or get_area_por_topico(topico)
        ementa_resolvida = ementa or get_descricao_topico(topico)
        bloco_ementa = f"\nEMENTA OFICIAL DO EDITAL PARA ESTE TÓPICO:\n{ementa_resolvida}\n" if ementa_resolvida else ""
        bloco_evitar = ""
        if evitar_subtemas:
            lista_evitar = "\n".join(f"  - {s}" for s in evitar_subtemas[-60:])
            bloco_evitar = (
                "\nSUBTEMAS E CASOS JÁ GERADOS NESTE TÓPICO (PROIBIDO REPETIR OS MESMOS ARTIGOS/SITUAÇÕES — "
                f"EXPLORE OUTROS PONTOS DA EMENTA):\n{lista_evitar}\n"
            )
        diretriz_nivel = DIRETRIZES_NIVEL.get(nivel, DIRETRIZES_NIVEL["medio"])

        exemplo_real = get_exemplo_fgv_por_area(area_resolvida)
        alts_exemplo_txt = "\n".join(exemplo_real["alternativas"])

        prompt = f"""
Você é um examinador sênior da banca Fundação Getulio Vargas (FGV), responsável pela elaboração da Prova Objetiva (1ª Fase) do {EDITAL_INFO['exame']} da OAB.

Gere {max_questoes} questão(ões) objetiva(s) INÉDITA(S) de altíssima qualidade jurídica sobre:
- DISCIPLINA: "{area_resolvida}"
- TÓPICO: "{topico}"{bloco_ementa}{bloco_evitar}
- DIFICULDADE: {diretriz_nivel}
- DIVERSIDADE INTERNA OBRIGATÓRIA: Cada uma das {max_questoes} questões geradas agora DEVE abordar um instituto, artigo ou situação fática DISTINTA dentro do tópico, sem repetir personagens ou teses jurídicas entre si.

ANATOMIA EXATA DAS QUESTÕES REAIS DA FGV (CALIBRADA PELO 47º EXAME DE ORDEM):
1. ESTRUTURA EM 3 A 4 PARÁGRAFOS CURTOS (separados por "\\n\\n" no campo "enunciado"):
   - 1º parágrafo: Apresente o cenário fático concreto com personagens nomeados ("O Estado Alfa...", "O Município Beta...", "A sociedade empresária Horizonte Ltda....", "O advogado Fabrício...", "Mariana, empregada...").
   - 2º parágrafo (e 3º se necessário): Introduza o conflito jurídico, ato administrativo, decisão judicial ou controvérsia e a consulta profissional feita a você ("Diante disso, [personagem] procurou você, para, na qualidade de advogado(a), prestar-lhe a devida orientação jurídica."). *Em Filosofia do Direito ou Direitos Humanos, admite-se iniciar com breve citação clássica/doutrinária.*
   - Último parágrafo (comando único e curto da FGV — NUNCA duplique o comando): "Diante dessa situação hipotética, assinale a afirmativa correta.", "Sobre o caso narrado, à luz do disposto na Lei nº ..., assinale a afirmativa correta." ou "Assinale a opção que apresenta, corretamente, a orientação jurídica prestada."
2. SIMETRIA DAS 4 ALTERNATIVAS (A, B, C e D):
   - Gere EXATAMENTE 4 alternativas (A, B, C e D), sendo EXATAMENTE 1 verdadeira ("is_correta": true) e EXATAMENTE 3 FALSAS ("is_correta": false). NUNCA gere alternativa E e NUNCA deixe duas alternativas verdadeiras.
   - As 4 alternativas devem ter extensão equilibrada entre si (22 a 50 palavras cada) e estrutura gramatical paralela, sem incluir "(A)" dentro do campo "texto".
3. BLINDAGEM ANTI-ANULAÇÃO (CRITÉRIO DA BANCA RECURSAL FGV):
   - FECHAMENTO FÁTICO COMPLETO (SEM SPOILER): Se a regra depender da existência/omissão de cláusula contratual, caráter efetivo vs. comissionado do cargo, dolo principal vs. acidental, trânsito em julgado ou prazo, explicite o fato no enunciado, mas JAMAIS transcreva a regra legal no enunciado.
   - COERÊNCIA FATO ↔ SÚMULA/LEI: Verifique com rigor prazos, percentuais, quóruns e números de artigos vigentes até {EDITAL_INFO['data_publicacao']} e jurisprudência vinculante do STF, STJ, TST e TSE.
4. GABARITO COMENTADO COMPLETO (SEM CITAR LETRAS A/B/C/D):
   - No campo "comentario", fundamente diretamente a tese jurídica correta com os artigos de lei, súmulas ou teses vinculantes aplicáveis e explique por que as outras teses são falsas, SEM escrever "A alternativa A/B/C/D..." (pois a ordem das alternativas será embaralhada posteriormente pelo sistema).

EXEMPLO REAL APLICADO PELA FGV NO 47º EXAME DE ORDEM (USE APENAS COMO MODELO DE ESTILO, CADÊNCIA E EXTENSÃO — CRIE CASOS 100% INÉDITOS E DISTINTOS):
---
{exemplo_real['enunciado']}

{alts_exemplo_txt}
---

Retorne APENAS um array JSON válido (sem blocos Markdown), seguindo exatamente este schema:
{{
  "vinheta": "Resumo curto do subtema jurídico",
  "enunciado": "1º parágrafo do caso prático.\\n\\n2º parágrafo com o desdobramento e consulta ao advogado.\\n\\nComando final único no padrão FGV.",
  "nivel": "{nivel}",
  "area": "{area_resolvida}",
  "fonte": "Inédita — Padrão FGV / 48º Exame OAB",
  "ano": 2026,
  "alternativas": [
    {{"letra": "A", "texto": "Texto da alternativa correta.", "is_correta": true}},
    {{"letra": "B", "texto": "Texto de distrator falso 1.", "is_correta": false}},
    {{"letra": "C", "texto": "Texto de distrator falso 2.", "is_correta": false}},
    {{"letra": "D", "texto": "Texto de distrator falso 3.", "is_correta": false}}
  ],
  "topicos": ["{topico}"],
  "comentario": "Justificativa jurídica detalhada da tese correta e refutação das teses incorretas, citando dispositivos legais e jurisprudência pacificada, sem mencionar letras A, B, C ou D.",
  "referencias": [
    {{"titulo": "Diploma Legal ou Súmula/Precedente", "autores": "Artigo(s) ou Tribunal Superior correspondente"}}
  ]
}}
"""
        print(f"⚖️  Solicitando {max_questoes} questão(ões) FGV/OAB [{area_resolvida} | {nivel.upper()}] sobre '{topico}'...")

        questoes_brutas = self._chamar_gemini_json(prompt, temperature=0.7)
        if not questoes_brutas:
            return []

        if isinstance(questoes_brutas, dict):
            questoes_brutas = [questoes_brutas]

        if self.revisar_banca:
            print(f"   🔍 Auditando validade jurídica (Banca Recursal FGV)...")
            questoes_brutas = self._revisar_como_banca_fgv(questoes_brutas)

        questoes_validas = []
        for qb in questoes_brutas:
            q_norm = self._normalizar_questao(qb, topico=topico, area_padrao=area_resolvida, nivel=nivel)
            if q_norm:
                questoes_validas.append(q_norm)
            else:
                print("   ⚠️ Questão descartada por não atender ao formato estrito de 4 alternativas (A-D) com 1 correta.")

        return questoes_validas


if __name__ == "__main__":
    try:
        agente = GeminiAgent()
        resultados = agente.scrape(
            "Atividade de Advocacia, Direitos e Prerrogativas",
            max_questoes=2,
            nivel="medio",
        )
        print(json.dumps(resultados, indent=2, ensure_ascii=False))
    except Exception as ex:
        print(ex)
