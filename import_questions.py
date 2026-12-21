import json
import os
from database import SessionLocal
from models import Questao, Alternativa, Topico, Referencia, NivelDificuldade, AreaConhecimento
from edital_oab import get_area_por_topico
from sqlalchemy.orm import Session
from tqdm import tqdm


def resolver_area(area_raw: str, topicos: list[str]) -> AreaConhecimento:
    if area_raw:
        try:
            return AreaConhecimento(area_raw)
        except ValueError:
            for member in AreaConhecimento:
                if member.name.lower() == area_raw.lower() or member.value.lower() == area_raw.lower():
                    return member
    if topicos:
        try:
            return AreaConhecimento(get_area_por_topico(topicos[0]))
        except ValueError:
            pass
    return AreaConhecimento.ETICA_OAB


def import_from_json(json_path: str):
    if not os.path.exists(json_path):
        print(f"Erro: Arquivo {json_path} não encontrado.")
        return

    print(f"Lendo {json_path}...")
    with open(json_path, "r", encoding="utf-8") as f:
        payload = json.load(f)

    data = payload.get("questoes", payload) if isinstance(payload, dict) else payload

    print(f"Iniciando importação de {len(data)} questões OAB/FGV no Banco de Dados...")

    db: Session = SessionLocal()
    topicos_cache = {t.nome: t for t in db.query(Topico).all()}

    try:
        for idx, item in enumerate(tqdm(data, desc="Importando"), start=1):
            nivel_str = (item.get("nivel") or "medio").lower()
            try:
                nivel = NivelDificuldade(nivel_str)
            except ValueError:
                nivel = NivelDificuldade.MEDIO

            topicos_item = item.get("topicos", [])
            area = resolver_area(item.get("area", ""), topicos_item)

            nova_questao = Questao(
                enunciado=item.get("enunciado"),
                vinheta=item.get("vinheta"),
                area=area,
                nivel=nivel,
                fonte=item.get("fonte"),
                ano=item.get("ano"),
                comentario=item.get("comentario"),
                url_origem=item.get("url_origem"),
            )

            for alt_data in item.get("alternativas", []):
                nova_alt = Alternativa(
                    letra=alt_data.get("letra"),
                    texto=alt_data.get("texto"),
                    is_correta=bool(alt_data.get("is_correta", alt_data.get("correta", False))),
                )
                nova_questao.alternativas.append(nova_alt)

            for ref_data in item.get("referencias", []):
                nova_questao.referencias.append(Referencia(
                    titulo=ref_data.get("titulo"),
                    autores=ref_data.get("autores"),
                    pagina=ref_data.get("pagina"),
                    url=ref_data.get("url"),
                ))

            for t_nome in topicos_item:
                if t_nome not in topicos_cache:
                    novo_t = Topico(nome=t_nome, area=area.value)
                    db.add(novo_t)
                    db.flush()
                    topicos_cache[t_nome] = novo_t
                nova_questao.topicos.append(topicos_cache[t_nome])

            db.add(nova_questao)

            if idx % 50 == 0:
                db.commit()

        db.commit()
        print("\nImportação concluída com sucesso! 🚀")

    except Exception as e:
        db.rollback()
        print(f"\nErro durante a importação: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    import_from_json("questoes_db.json")
