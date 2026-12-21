"""
Gera questões DIFÍCEIS no padrão FGV/OAB (48º Exame) para os tópicos cadastrados no banco.
"""
import sys
import time
import argparse
import subprocess
from tqdm import tqdm
from database import SessionLocal
from models import Topico


def main():
    parser = argparse.ArgumentParser(description="Gerar questões DIFÍCEIS OAB/FGV")
    parser.add_argument("--area", default="", help="Filtrar por disciplina da OAB")
    parser.add_argument("--max", type=int, default=5, help="Questões por tópico (padrão: 5)")
    parser.add_argument("--delay", type=int, default=15, help="Segundos de pausa entre tópicos (rate limit)")
    args = parser.parse_args()

    db = SessionLocal()
    query = db.query(Topico).order_by(Topico.id)
    if args.area:
        query = query.filter(Topico.area == args.area)
    topicos = [(t.nome, t.area or "") for t in query.all() if t.nome.strip() and not t.nome.startswith("Documento Gen")]
    db.close()

    print(f"Encontrados {len(topicos)} tópicos OAB para geração de questões DIFÍCEIS.")

    for idx, (nome, area) in enumerate(topicos, start=1):
        print("\n==========================================")
        print(f"[{idx}/{len(topicos)}] Gerando {args.max} questões DIFÍCEIS [{area}] para: {nome}")
        print("==========================================")
        cmd = [
            sys.executable, "scraper/run_scraper.py",
            "--source", "gemini",
            "--topico", nome,
            "--nivel", "dificil",
            "--max", str(args.max),
            "--workers", "1",
        ]
        if area:
            cmd.extend(["--area", area])
        subprocess.run(cmd)

        if idx < len(topicos) and args.delay > 0:
            print(f"Aguardando {args.delay}s para respeitar o Rate Limit do Gemini...")
            for _ in tqdm(range(args.delay), desc="Rate Limit Timer"):
                time.sleep(1)


if __name__ == "__main__":
    main()
