"""
Gera um Simulado completo de 80 questões da 1ª Fase da OAB (padrão FGV — 48º Exame)
respeitando a proporção oficial das 20 disciplinas do Edital (item 3.4.1 e 3.4.1.1).
"""
import sys
import time
import random
import argparse
import subprocess
from edital_oab import DISTRIBUICAO_1_FASE, TOPICOS_EDITAL_OAB


def main():
    parser = argparse.ArgumentParser(description="Gerar Simulado de 80 questões da 1ª Fase OAB/FGV")
    parser.add_argument("--nivel", default="medio", choices=["facil", "medio", "dificil", "misto"],
                        help="Nível das questões ou 'misto' (25% fáceis, 50% médias, 25% difíceis)")
    parser.add_argument("--delay", type=int, default=8, help="Segundos de pausa entre chamadas à API")
    parser.add_argument("--dry-run", action="store_true", help="Não salva no banco, apenas testa")
    args = parser.parse_args()

    niveis_ciclo = ["facil", "medio", "medio", "dificil"]
    total_planejado = sum(DISTRIBUICAO_1_FASE.values())
    print(f"⚖️  Iniciando geração de Simulado 1ª Fase OAB/FGV ({total_planejado} questões em 20 disciplinas)...")

    step = 0
    for disciplina, qtd_disciplina in DISTRIBUICAO_1_FASE.items():
        topicos_disc = [t for t in TOPICOS_EDITAL_OAB if t["area"] == disciplina]
        if not topicos_disc:
            continue

        # Distribuir qtd_disciplina entre os tópicos da disciplina
        escolhidos = {}
        for i in range(qtd_disciplina):
            t = topicos_disc[i % len(topicos_disc)]
            escolhidos[t["nome"]] = escolhidos.get(t["nome"], 0) + 1

        for nome_topico, qtd in escolhidos.items():
            step += 1
            nivel = random.choice(niveis_ciclo) if args.nivel == "misto" else args.nivel
            print(f"\n▸ [{disciplina}] {nome_topico} — {qtd} questão(ões) ({nivel.upper()})")
            cmd = [
                sys.executable, "scraper/run_scraper.py",
                "--source", "gemini",
                "--area", disciplina,
                "--topico", nome_topico,
                "--nivel", nivel,
                "--max", str(qtd),
                "--workers", "1",
            ]
            if args.dry_run:
                cmd.append("--dry-run")
            subprocess.run(cmd)
            if args.delay > 0:
                time.sleep(args.delay)

    print("\n✅ Geração do Simulado OAB/FGV concluída!")


if __name__ == "__main__":
    main()
