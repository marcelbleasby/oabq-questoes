"""
Script unificado para gerar/importar questões da OAB (padrão FGV — 48º Exame) e salvar no banco de dados.

Uso:
    python scraper/run_scraper.py --source gemini --topico "Controle de Constitucionalidade e Súmula Vinculante" --max 5
    python scraper/run_scraper.py --source gemini --area "Ética e Estatuto da OAB" --max 3 --nivel medio
    python scraper/run_scraper.py --source gemini --topico all --max 2 --workers 2
    python scraper/run_scraper.py --list-topicos
"""
import sys
import os
import concurrent.futures

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import argparse
from database import init_db, SessionLocal
from models import Questao, Alternativa, Topico, Referencia, AreaConhecimento, NivelDificuldade
from edital_oab import TOPICOS_EDITAL_OAB, DISTRIBUICAO_1_FASE, get_area_por_topico

SCRAPERS = {
    "gemini": "scraper.gemini_agent.GeminiAgent",
    "fgv_pdf": "scraper.oab_fgv_pdf_scraper.OabFgvPdfScraper",
    "pdf": "scraper.generic_pdf_scraper.GenericPdfScraper",
}


def get_scraper(source: str):
    if source not in SCRAPERS:
        raise ValueError(f"Fonte desconhecida: {source}. Opções: {list(SCRAPERS.keys())}")
    module_path, class_name = SCRAPERS[source].rsplit(".", 1)
    import importlib
    module = importlib.import_module(module_path)
    return getattr(module, class_name)()


def resolver_area_enum(area_str: str, topicos_nomes: list[str]) -> AreaConhecimento:
    if area_str:
        try:
            return AreaConhecimento(area_str)
        except ValueError:
            for member in AreaConhecimento:
                if member.name.lower() == area_str.lower() or member.value.lower() == area_str.lower():
                    return member
    if topicos_nomes:
        inferida = get_area_por_topico(topicos_nomes[0])
        try:
            return AreaConhecimento(inferida)
        except ValueError:
            pass
    return AreaConhecimento.ETICA_OAB


def salvar_questoes(questoes: list[dict]) -> int:
    db = SessionLocal()
    salvos = 0
    try:
        for q_raw in questoes:
            q_data = dict(q_raw)
            enunciado_full = (q_data.get("enunciado") or "").strip()
            enunciado_chave = enunciado_full[:220]
            if not enunciado_chave:
                continue

            prefix_escaped = (
                enunciado_chave.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            )
            existente = db.query(Questao).filter(
                Questao.enunciado.like(prefix_escaped + "%", escape="\\")
            ).first()
            if existente:
                print(f"  ⏭  Já existe: {enunciado_chave[:55]}...")
                continue

            topico_nomes = q_data.pop("topicos", [])
            alternativas_data = q_data.pop("alternativas", [])
            referencias_data = q_data.pop("referencias", [])
            q_data.pop("numero_prova", None)

            area_enum = resolver_area_enum(q_data.get("area", ""), topico_nomes)
            q_data["area"] = area_enum

            try:
                q_data["nivel"] = NivelDificuldade((q_data.get("nivel") or "medio").lower())
            except ValueError:
                q_data["nivel"] = NivelDificuldade.MEDIO

            questao = Questao(**q_data)

            # Tópicos
            for nome in topico_nomes:
                t = db.query(Topico).filter_by(nome=nome).first()
                if not t:
                    t = Topico(nome=nome, area=area_enum.value)
                    db.add(t)
                    db.flush()
                elif not t.area:
                    t.area = area_enum.value
                questao.topicos.append(t)

            # Alternativas
            for alt in alternativas_data:
                questao.alternativas.append(Alternativa(
                    letra=alt["letra"],
                    texto=alt["texto"],
                    is_correta=bool(alt.get("is_correta", alt.get("correta", False))),
                ))

            # Referências
            for ref in referencias_data:
                questao.referencias.append(Referencia(
                    titulo=ref.get("titulo"),
                    autores=ref.get("autores"),
                    pagina=ref.get("pagina"),
                    url=ref.get("url"),
                ))

            db.add(questao)
            db.flush()
            salvos += 1
            print(f"   ✅ Q{questao.id} [{area_enum.value}]: {questao.enunciado[:55]}...")

        db.commit()
    except Exception as e:
        db.rollback()
        print(f"❌ Erro ao salvar: {e}")
        raise
    finally:
        db.close()
    return salvos


def listar_topicos_edital():
    print("\n📚 Disciplinas e Tópicos do 48º Exame de Ordem Unificado (OAB/FGV):\n")
    for disciplina, qtd in DISTRIBUICAO_1_FASE.items():
        print(f"▸ {disciplina} ({qtd} questões na 1ª Fase)")
        for item in TOPICOS_EDITAL_OAB:
            if item["area"] == disciplina:
                print(f"    • {item['nome']}")
    print()


def main():
    parser = argparse.ArgumentParser(description="Gerador/Importador de questões OAB (Banca FGV — 48º Exame)")
    parser.add_argument("--source", "-s", default="gemini", help="Fonte (gemini, pdf)")
    parser.add_argument(
        "--topico", "-t",
        default="",
        help="Tópico(s) separados por ';', ou 'all' para todos os tópicos do edital/disciplina",
    )
    parser.add_argument(
        "--area", "-a",
        default="",
        help="Filtrar ou definir disciplina da OAB (ex: 'Direito Constitucional', 'Ética e Estatuto da OAB')",
    )
    parser.add_argument("--max", "-m", type=int, default=5, help="Quantidade de questões por tópico")
    parser.add_argument("--workers", "-w", type=int, default=1, help="Número de workers paralelos")
    parser.add_argument(
        "--nivel",
        type=str,
        default="medio",
        choices=["facil", "medio", "dificil"],
        help="Nível de dificuldade das questões (facil, medio, dificil)",
    )
    parser.add_argument("--list-sources", action="store_true", help="Listar fontes disponíveis")
    parser.add_argument("--list-topicos", action="store_true", help="Listar disciplinas e tópicos do 48º Exame OAB")
    parser.add_argument("--gabarito", default="", help="URL/caminho do PDF de gabarito FGV ou string '1A,2B,...' (para --source fgv_pdf)")
    parser.add_argument("--dry-run", action="store_true", help="Não salva no banco, apenas exibe no terminal")

    args = parser.parse_args()

    if args.list_sources:
        print("Fontes disponíveis:")
        for k in SCRAPERS:
            print(f"  - {k}")
        return

    if args.list_topicos:
        listar_topicos_edital()
        return

    # Resolver lista de tópicos (nome, area, ementa)
    itens_alvo: list[dict] = []
    topicos_arg = args.topico.strip()
    area_arg = args.area.strip()

    if args.source in ("fgv_pdf", "pdf"):
        if not topicos_arg:
            print("❌ Para --source fgv_pdf ou pdf, informe a URL ou caminho do PDF em --topico.")
            return
        itens_alvo.append({"nome": topicos_arg, "area": area_arg, "descricao": ""})
    elif topicos_arg.lower() == "all" or (not topicos_arg and area_arg):
        for item in TOPICOS_EDITAL_OAB:
            if not area_arg or item["area"].lower() == area_arg.lower():
                itens_alvo.append(item)
        if not itens_alvo and area_arg:
            print(f"⚠️ Nenhuma disciplina encontrada com o nome '{area_arg}'. Use --list-topicos para conferir.")
            return
    elif topicos_arg:
        separador = ";" if ";" in topicos_arg else ","
        nomes = [t.strip() for t in topicos_arg.split(separador) if t.strip()]
        # Se o nome do próprio tópico contiver vírgula (ex: "Inscrição, Sociedade de Advogados..."), verifica correspondência inteira primeiro
        correspondencia_exata = next((i for i in TOPICOS_EDITAL_OAB if i["nome"].lower() == topicos_arg.lower()), None)
        if correspondencia_exata:
            itens_alvo.append(correspondencia_exata)
        else:
            for nome in nomes:
                match = next((i for i in TOPICOS_EDITAL_OAB if i["nome"].lower() == nome.lower()), None)
                if match:
                    itens_alvo.append(match)
                else:
                    itens_alvo.append({
                        "nome": nome,
                        "area": area_arg or get_area_por_topico(nome),
                        "descricao": "",
                    })
    else:
        # Tópico padrão: Ética OAB
        itens_alvo.append(TOPICOS_EDITAL_OAB[0])

    print(
        f"🚀 Iniciando geração ({args.source}) | Tópicos: {len(itens_alvo)} | "
        f"Questões/tópico: {args.max} | Nível: {args.nivel} | Workers: {args.workers}"
    )

    todas_questoes = []

    def extrair_item(item: dict):
        try:
            scraper = get_scraper(args.source)
            kwargs = {"topico": item["nome"], "max_questoes": args.max}
            if args.source == "gemini":
                kwargs["nivel"] = args.nivel
                kwargs["area"] = item.get("area") or area_arg or None
                kwargs["ementa"] = item.get("descricao") or None
            elif args.source == "fgv_pdf" and args.gabarito:
                kwargs["gabarito"] = args.gabarito
            return scraper.scrape(**kwargs)
        except Exception as e:
            print(f"❌ Erro ao processar tópico '{item['nome']}': {e}")
            return []

    if len(itens_alvo) <= 1 or args.workers <= 1:
        for item in itens_alvo:
            todas_questoes.extend(extrair_item(item))
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
            future_to_item = {executor.submit(extrair_item, item): item for item in itens_alvo}
            from tqdm import tqdm
            for future in tqdm(
                concurrent.futures.as_completed(future_to_item),
                total=len(itens_alvo),
                desc="Progresso OAB/FGV",
                unit="tópico",
            ):
                item = future_to_item[future]
                try:
                    res = future.result()
                    if res:
                        todas_questoes.extend(res)
                except Exception as e:
                    tqdm.write(f"❌ Worker falhou para '{item['nome']}': {e}")

    if not todas_questoes:
        print("⚠️ Nenhuma questão gerada/extraída.")
        return

    print(f"\n📊 {len(todas_questoes)} questão(ões) obtida(s) no total.")

    if args.dry_run:
        for idx, q in enumerate(todas_questoes, start=1):
            print(f"\n[DRY RUN #{idx}] [{q.get('area')} | {q.get('nivel')}] {q.get('enunciado', '')[:120]}...")
            for alt in q.get("alternativas", []):
                flag = "✓" if alt.get("is_correta") else " "
                print(f"   ({flag}) {alt['letra']}) {alt['texto'][:90]}")
        return

    init_db()
    salvos = salvar_questoes(todas_questoes)
    print(f"\n🎉 {salvos} questão(ões) salva(s) no banco de dados.")


if __name__ == "__main__":
    main()
