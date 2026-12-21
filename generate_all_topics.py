"""
Gera questões OAB/FGV (48º Exame) para todos os tópicos cadastrados no banco
(ou filtrados por uma disciplina específica via --area).
"""
import sys
import argparse
import subprocess
from database import SessionLocal
from models import Topico


def main():
    parser = argparse.ArgumentParser(description="Gerar questões OAB/FGV para todos os tópicos")
    parser.add_argument("--area", default="", help="Filtrar por disciplina específica da OAB")
    parser.add_argument("--max", type=int, default=2, help="Quantidade de questões por tópico")
    parser.add_argument("--nivel", default="medio", choices=["facil", "medio", "dificil"])
    args = parser.parse_args()

    db = SessionLocal()
    query = db.query(Topico).order_by(Topico.id)
    if args.area:
        query = query.filter(Topico.area == args.area)
    topicos = [(t.nome, t.area or "") for t in query.all() if t.nome.strip()]
    db.close()

    print(f"Encontrados {len(topicos)} tópicos OAB na base.")

    for nome, area in topicos:
        print("\n==========================================")
        print(f"Gerando questões [{area or 'OAB'} | {args.nivel.upper()}] para: {nome}")
        print("==========================================")
        cmd = [
            sys.executable,
            "scraper/run_scraper.py",
            "--source", "gemini",
            "--topico", nome,
            "--nivel", args.nivel,
            "--max", str(args.max),
            "--workers", "1",
        ]
        if area:
            cmd.extend(["--area", area])
        subprocess.run(cmd)


if __name__ == "__main__":
    main()
