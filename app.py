import os
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from sqlalchemy import or_, func
from database import init_db, SessionLocal
from models import Questao, Topico, Alternativa, Referencia, AreaConhecimento, NivelDificuldade
from edital_oab import EDITAL_INFO, DISTRIBUICAO_1_FASE
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder="public/static", static_url_path="/static")
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-key")


def get_db():
    return SessionLocal()


@app.context_processor
def inject_edital_info():
    return {"edital_info": EDITAL_INFO}


# ─── Rotas principais ──────────────────────────────────────────────────────────

@app.route("/")
def index():
    db = get_db()
    try:
        busca = request.args.get("q", "").strip()
        topico_id = request.args.get("topico", type=int)
        area = request.args.get("area", "").strip()
        nivel = request.args.get("nivel", "").strip()
        page = request.args.get("page", 1, type=int)
        per_page = 10

        query = db.query(Questao)

        if busca:
            query = query.filter(
                or_(
                    Questao.enunciado.ilike(f"%{busca}%"),
                    Questao.vinheta.ilike(f"%{busca}%"),
                    Questao.comentario.ilike(f"%{busca}%"),
                    Questao.fonte.ilike(f"%{busca}%"),
                )
            )
        if topico_id:
            query = query.filter(Questao.topicos.any(Topico.id == topico_id))
        if area:
            try:
                query = query.filter(Questao.area == AreaConhecimento(area))
            except ValueError:
                pass
        if nivel:
            try:
                query = query.filter(Questao.nivel == NivelDificuldade(nivel))
            except ValueError:
                pass

        total = query.count()
        questoes = (
            query.order_by(Questao.created_at.desc(), Questao.id.desc())
            .offset((page - 1) * per_page)
            .limit(per_page)
            .all()
        )

        topicos_query = db.query(Topico)
        if area:
            topicos_query = topicos_query.filter(Topico.area == area)
        topicos = topicos_query.order_by(Topico.area, Topico.nome).all()
        total_pages = (total + per_page - 1) // per_page

        stats = {
            "total": db.query(func.count(Questao.id)).scalar(),
            "faceis": db.query(func.count(Questao.id)).filter(Questao.nivel == NivelDificuldade.FACIL).scalar(),
            "medias": db.query(func.count(Questao.id)).filter(Questao.nivel == NivelDificuldade.MEDIO).scalar(),
            "dificeis": db.query(func.count(Questao.id)).filter(Questao.nivel == NivelDificuldade.DIFICIL).scalar(),
            "topicos": db.query(func.count(Topico.id)).scalar(),
            "disciplinas": len(AreaConhecimento),
        }

        return render_template(
            "index.html",
            questoes=questoes,
            topicos=topicos,
            areas=AreaConhecimento,
            niveis=NivelDificuldade,
            busca=busca,
            topico_id=topico_id,
            area=area,
            nivel=nivel,
            page=page,
            total_pages=total_pages,
            total=total,
            stats=stats,
        )
    finally:
        db.close()


@app.route("/questao/<int:id>")
def ver_questao(id):
    db = get_db()
    try:
        questao = db.query(Questao).filter_by(id=id).first()
        if not questao:
            flash("Questão não encontrada.", "error")
            return redirect(url_for("index"))
        revelar = request.args.get("revelar", "0") == "1"
        return render_template("questao.html", questao=questao, revelar=revelar)
    finally:
        db.close()


@app.route("/questao/nova", methods=["GET", "POST"])
def nova_questao():
    db = get_db()
    try:
        topicos = db.query(Topico).order_by(Topico.area, Topico.nome).all()
        if request.method == "POST":
            try:
                questao = Questao(
                    enunciado=request.form["enunciado"].strip(),
                    vinheta=request.form.get("vinheta", "").strip() or None,
                    area=AreaConhecimento(request.form["area"]),
                    nivel=NivelDificuldade(request.form["nivel"]),
                    fonte=request.form.get("fonte", "").strip() or None,
                    ano=int(request.form["ano"]) if request.form.get("ano") else None,
                    comentario=request.form.get("comentario", "").strip() or None,
                    url_origem=request.form.get("url_origem", "").strip() or None,
                )

                # Padrão OAB/FGV (item 3.4.1.4 do Edital): 4 alternativas A, B, C e D
                letras = ["A", "B", "C", "D"]
                correta = request.form.get("correta", "A")
                for letra in letras:
                    texto = request.form.get(f"alt_{letra}", "").strip()
                    if texto:
                        questao.alternativas.append(
                            Alternativa(letra=letra, texto=texto, is_correta=(letra == correta))
                        )

                topico_ids = request.form.getlist("topicos")
                for tid in topico_ids:
                    t = db.query(Topico).filter_by(id=int(tid)).first()
                    if t:
                        questao.topicos.append(t)

                ref_titulo = request.form.get("ref_titulo", "").strip()
                if ref_titulo:
                    questao.referencias.append(Referencia(
                        titulo=ref_titulo,
                        autores=request.form.get("ref_autores", "").strip() or None,
                        pagina=request.form.get("ref_pagina", "").strip() or None,
                        url=request.form.get("ref_url", "").strip() or None,
                    ))

                db.add(questao)
                db.commit()
                flash("Questão OAB/FGV adicionada com sucesso!", "success")
                return redirect(url_for("ver_questao", id=questao.id))
            except Exception as e:
                db.rollback()
                flash(f"Erro ao salvar: {e}", "error")

        return render_template(
            "nova_questao.html",
            topicos=topicos,
            areas=AreaConhecimento,
            niveis=NivelDificuldade,
        )
    finally:
        db.close()


@app.route("/questao/<int:id>/editar", methods=["GET", "POST"])
def editar_questao(id):
    db = get_db()
    try:
        questao = db.query(Questao).filter_by(id=id).first()
        if not questao:
            flash("Questão não encontrada.", "error")
            return redirect(url_for("index"))
        topicos = db.query(Topico).order_by(Topico.area, Topico.nome).all()

        if request.method == "POST":
            try:
                questao.enunciado = request.form["enunciado"].strip()
                questao.vinheta = request.form.get("vinheta", "").strip() or None
                questao.area = AreaConhecimento(request.form["area"])
                questao.nivel = NivelDificuldade(request.form["nivel"])
                questao.fonte = request.form.get("fonte", "").strip() or None
                questao.ano = int(request.form["ano"]) if request.form.get("ano") else None
                questao.comentario = request.form.get("comentario", "").strip() or None
                questao.url_origem = request.form.get("url_origem", "").strip() or None

                letras = ["A", "B", "C", "D"]
                correta = request.form.get("correta", "A")
                for alt in list(questao.alternativas):
                    db.delete(alt)
                db.flush()

                for letra in letras:
                    texto = request.form.get(f"alt_{letra}", "").strip()
                    if texto:
                        questao.alternativas.append(
                            Alternativa(letra=letra, texto=texto, is_correta=(letra == correta))
                        )

                questao.topicos = []
                for tid in request.form.getlist("topicos"):
                    t = db.query(Topico).filter_by(id=int(tid)).first()
                    if t:
                        questao.topicos.append(t)

                db.commit()
                flash("Questão atualizada com sucesso!", "success")
                return redirect(url_for("ver_questao", id=questao.id))
            except Exception as e:
                db.rollback()
                flash(f"Erro ao atualizar: {e}", "error")

        return render_template(
            "nova_questao.html",
            questao=questao,
            topicos=topicos,
            areas=AreaConhecimento,
            niveis=NivelDificuldade,
            editando=True,
        )
    finally:
        db.close()


@app.route("/questao/<int:id>/excluir", methods=["POST"])
def excluir_questao(id):
    db = get_db()
    try:
        questao = db.query(Questao).filter_by(id=id).first()
        if questao:
            db.delete(questao)
            db.commit()
            flash("Questão excluída.", "info")
    finally:
        db.close()
    return redirect(url_for("index"))


@app.route("/topicos")
def listar_topicos():
    db = get_db()
    try:
        topicos = db.query(Topico).order_by(Topico.area, Topico.nome).all()
        stats = {
            t.id: db.query(func.count(Questao.id)).filter(
                Questao.topicos.any(Topico.id == t.id)
            ).scalar()
            for t in topicos
        }
        # Agrupar por disciplina na ordem oficial do edital
        grupos = []
        for disciplina, peso in DISTRIBUICAO_1_FASE.items():
            itens = [t for t in topicos if t.area == disciplina]
            if itens:
                grupos.append({
                    "disciplina": disciplina,
                    "peso": peso,
                    "topicos": itens,
                })
        outros = [t for t in topicos if not t.area or t.area not in DISTRIBUICAO_1_FASE]
        if outros:
            grupos.append({"disciplina": "Outros Tópicos", "peso": None, "topicos": outros})

        return render_template("topicos.html", topicos=topicos, grupos=grupos, stats=stats)
    finally:
        db.close()


# ─── API JSON ─────────────────────────────────────────────────────────────────

@app.route("/api/edital")
def api_edital():
    return jsonify({
        **EDITAL_INFO,
        "distribuicao_1_fase": DISTRIBUICAO_1_FASE,
    })


@app.route("/api/topicos")
def api_topicos():
    db = get_db()
    try:
        topicos = db.query(Topico).order_by(Topico.area, Topico.nome).all()
        return jsonify([
            {"id": t.id, "nome": t.nome, "area": t.area, "descricao": t.descricao}
            for t in topicos
        ])
    finally:
        db.close()


@app.route("/api/questoes")
def api_questoes():
    db = get_db()
    try:
        questoes = db.query(Questao).order_by(Questao.id.desc()).all()
        return jsonify([{
            "id": q.id,
            "enunciado": q.enunciado,
            "vinheta": q.vinheta,
            "area": q.area.value if hasattr(q.area, "value") else q.area,
            "nivel": q.nivel.value if hasattr(q.nivel, "value") else q.nivel,
            "fonte": q.fonte,
            "ano": q.ano,
            "comentario": q.comentario,
            "topicos": [{"id": t.id, "nome": t.nome, "area": t.area} for t in q.topicos],
            "alternativas": [
                {"letra": a.letra, "texto": a.texto, "is_correta": a.is_correta, "correta": a.is_correta}
                for a in q.alternativas
            ],
            "referencias": [
                {"titulo": r.titulo, "autores": r.autores, "pagina": r.pagina, "url": r.url}
                for r in q.referencias
            ],
            "alternativa_correta": q.alternativa_correta.letra if q.alternativa_correta else None,
        } for q in questoes])
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5001)
