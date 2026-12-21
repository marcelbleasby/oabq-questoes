"""
Scraper para o Sanar Med (sanarmed.com).
Extrai questões de semiologia médica disponíveis publicamente.

NOTA: Este scraper busca páginas públicas de questões do Sanar.
      Verifique os Termos de Uso do site antes de usar em produção.
      Ajuste os seletores CSS caso o site seja atualizado.
"""
import re
from scraper.base_scraper import BaseScraper


class SanarScraper(BaseScraper):
    SOURCE_NAME = "Sanar Med"
    BASE_URL = "https://www.sanarmed.com"
    SEARCH_URL = "https://www.sanarmed.com/questoes"

    def scrape(self, topico: str = "semiologia", max_questoes: int = 30) -> list[dict]:
        print(f"🔎 Sanar Med — buscando questões de '{topico}'...")
        questoes = []

        # Busca paginada
        page = 1
        while len(questoes) < max_questoes:
            url = f"{self.SEARCH_URL}?q={topico}&page={page}"
            soup = self.get(url)
            if not soup:
                break

            cards = soup.select(".question-card, .questao-card, article.question")
            if not cards:
                print(f"  Nenhum card encontrado na página {page}. Verifique os seletores.")
                break

            for card in cards:
                q = self._parse_card(card, url)
                if q:
                    questoes.append(q)
                if len(questoes) >= max_questoes:
                    break

            page += 1
            if page > 20:  # limite de segurança
                break

        print(f"   {len(questoes)} questão(ões) extraída(s) do Sanar Med.")
        return questoes

    def _parse_card(self, card, url_origem: str) -> dict | None:
        """Extrai dados de um card de questão."""
        try:
            enunciado_el = card.select_one(".question-stem, .enunciado, p.question-text")
            if not enunciado_el:
                return None
            enunciado = enunciado_el.get_text(strip=True)

            alternativas = []
            for alt_el in card.select(".alternative, .alternativa, li.option"):
                letra_el = alt_el.select_one(".letter, .letra, span.option-letter")
                texto_el = alt_el.select_one(".text, .texto, span.option-text")
                if not letra_el or not texto_el:
                    continue
                letra = letra_el.get_text(strip=True).upper().replace(")", "").strip()
                texto = texto_el.get_text(strip=True)
                is_correta = "correct" in alt_el.get("class", []) or "correta" in alt_el.get("class", [])
                alternativas.append({"letra": letra, "texto": texto, "is_correta": is_correta})

            if len(alternativas) < 2:
                return None

            link_el = card.select_one("a[href]")
            url_questao = self.BASE_URL + link_el["href"] if link_el else url_origem

            return {
                "enunciado": enunciado,
                "vinheta": None,
                "area": "Semiologia Médica",
                "nivel": "medio",
                "fonte": self.SOURCE_NAME,
                "ano": self._extrair_ano(enunciado),
                "comentario": None,
                "url_origem": url_questao,
                "topicos": ["Semiologia Médica"],
                "alternativas": alternativas,
                "referencias": [],
            }
        except Exception as e:
            print(f"    Erro ao parsear card: {e}")
            return None

    def _extrair_ano(self, texto: str) -> int | None:
        match = re.search(r"\b(20\d{2}|19\d{2})\b", texto)
        return int(match.group()) if match else None
