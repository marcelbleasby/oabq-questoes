"""
Base Scraper — Estrutura padronizada para geradores/extratores de questões do Exame de Ordem (OAB/FGV).
Cada extrator específico deve herdar desta classe e implementar o método `scrape()`.
"""
import requests
from bs4 import BeautifulSoup
from typing import Optional
import time


class BaseScraper:
    """Classe base para extratores de questões OAB/FGV."""

    SOURCE_NAME = "base"
    BASE_URL = ""
    HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/125.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "pt-BR,pt;q=0.9",
    }

    def __init__(self, delay: float = 1.5):
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)

    def get(self, url: str, **kwargs) -> Optional[BeautifulSoup]:
        """Faz requisição GET e retorna BeautifulSoup ou None em caso de erro."""
        try:
            resp = self.session.get(url, timeout=15, **kwargs)
            resp.raise_for_status()
            time.sleep(self.delay)
            return BeautifulSoup(resp.text, "lxml")
        except requests.RequestException as e:
            print(f"   Erro ao acessar {url}: {e}")
            return None

    def scrape(self, topico: str = "Ética e Estatuto da OAB", max_questoes: int = 50) -> list[dict]:
        """
        Retorna lista de questões no formato:
        {
            "enunciado": str,
            "vinheta": str | None,
            "area": str,           # valor de AreaConhecimento (20 disciplinas OAB)
            "nivel": str,          # "facil" | "medio" | "dificil"
            "fonte": str,
            "ano": int | None,
            "comentario": str | None,
            "url_origem": str,
            "topicos": [str],
            "alternativas": [
                {"letra": str, "texto": str, "is_correta": bool}  # A, B, C, D
            ],
            "referencias": [
                {"titulo": str, "autores": str, "pagina": str, "url": str}
            ],
        }
        """
        raise NotImplementedError("Implemente o método scrape() em subclasses.")

    def _padronizar_nivel(self, texto: str) -> str:
        texto = texto.lower()
        if any(w in texto for w in ["fácil", "facil", "easy", "básico", "basico"]):
            return "facil"
        if any(w in texto for w in ["difícil", "dificil", "hard", "avançado"]):
            return "dificil"
        return "medio"

    def __repr__(self):
        return f"<{self.__class__.__name__} source={self.SOURCE_NAME}>"
