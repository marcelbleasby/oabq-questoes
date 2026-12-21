"""
Generic PDF Scraper.
Permite extrair questões de qualquer PDF público (URL) ou arquivo local (.pdf)
que siga o padrão de formatação (número. enunciado, alternativas a-e, gabarito no final).
Herda a lógica do QuestoesMedPdfScraper.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scraper.questoesmed_scraper import QuestoesMedPdfScraper

class GenericPdfScraper(QuestoesMedPdfScraper):
    """
    Parser genérico de PDFs.
    Espera receber a URL ou o caminho do arquivo no parâmetro 'topico'.
    """
    SOURCE_NAME = "Documento Externo/Local"

    def scrape(self, topico: str, max_questoes: int = 100) -> list[dict]:
        """
        'topico' aqui funciona como o caminho (URL http/https ou caminho local) do PDF.
        """
        url_or_path = topico.strip()
        if not url_or_path:
            print(" É necessário informar a URL ou o caminho local do PDF no argumento --topico.")
            return []

        pdf_bytes = None
        if url_or_path.startswith("http://") or url_or_path.startswith("https://"):
            print(f"📥 Baixando PDF de: {url_or_path}...")
            pdf_bytes = self._download_pdf(url_or_path)
            pagina_fonte = url_or_path
        elif os.path.exists(url_or_path):
            print(f"📂 Lendo PDF local: {url_or_path}...")
            try:
                with open(url_or_path, "rb") as f:
                    pdf_bytes = f.read()
            except Exception as e:
                print(f" Erro ao ler PDF local: {e}")
            pagina_fonte = f"file://{os.path.abspath(url_or_path)}"
        else:
            print(f" Caminho ou URL inválido: {url_or_path}")
            return []

        if not pdf_bytes:
            return []

        # Nome do tópico passa a ser o nome do arquivo/documento (genérico)
        nome_doc = os.path.basename(url_or_path) if not url_or_path.endswith("/") else "Documento Genérico"
        source_mock = {
            "topico": f"Documento Genérico - {nome_doc}",
            "pagina_fonte": pagina_fonte
        }

        print(f" Extraindo texto do PDF...")
        texto = self._extrair_texto(pdf_bytes)
        if not texto:
            print(" Não foi possível extrair texto do PDF.")
            return []

        print(f"🧩 Parseando questões...")
        questoes = self._parsear_questoes(texto, source_mock)
        print(f" {len(questoes)} questão(ões) extraída(s) de '{source_mock['topico']}'.")
        return questoes[:max_questoes]
