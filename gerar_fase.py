"""
Orquestrador de geração e aprovação de questões OAB/FGV (48º Exame) em 20 Fases por Categoria (Disciplina),
ordenadas pelo peso na 1ª Fase da OAB, com SALVAMENTO INCREMENTAL ATÔMICO e RETOMADA AUTOMÁTICA (checkpoint).

Fluxo:
  1. Listar fases, metas e progresso incremental em fases_staging/ e no banco:
     python3 gerar_fase.py --listar

  2. Gerar (ou retomar automaticamente) uma fase em staging/dry-run (salva a cada lote concluído):
     python3 gerar_fase.py --fase 2

  3. Gerar um bloco/intervalo de fases em sequência com checkpoint incremental:
     python3 gerar_fase.py --fase 2 --ate-fase 6

  4. Aprovar e gravar no banco MySQL uma fase revisada:
     python3 gerar_fase.py --fase 1 --aprovar
"""
import os
import re
import json
import threading
import unicodedata
import argparse
import concurrent.futures
from collections import Counter
from datetime import datetime, timezone
from typing import Optional

from database import init_db, SessionLocal
from models import Questao, AreaConhecimento
from edital_oab import DISTRIBUICAO_1_FASE, TOPICOS_EDITAL_OAB
from scraper.gemini_agent import GeminiAgent
from scraper.run_scraper import salvar_questoes

STAGING_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fases_staging")
NIVEIS_ORDEM = ("facil", "medio", "dificil")

# Ordena as 20 disciplinas por maior peso na prova oficial (mantendo ordem do caderno como desempate)
FASES_ORDENADAS = sorted(
    list(DISTRIBUICAO_1_FASE.items()),
    key=lambda item: (-item[1]),
)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def slugify(texto: str) -> str:
    nfkd = unicodedata.normalize("NFKD", texto)
    ascii_str = "".join(c for c in nfkd if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "_", ascii_str.lower()).strip("_")


def caminho_staging_fase(num_fase: int, disciplina: str) -> str:
    os.makedirs(STAGING_DIR, exist_ok=True)
    return os.path.join(STAGING_DIR, f"fase_{num_fase:02d}_{slugify(disciplina)}.json")


def carregar_staging_existente(caminho: str) -> Optional[dict]:
    if not os.path.exists(caminho):
        return None
    try:
        with open(caminho, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and isinstance(data.get("questoes"), list):
            return data
    except Exception as exc:
        print(f"⚠️ Aviso: não foi possível ler checkpoint existente ({caminho}): {exc}")
    return None


def listar_fases(por_nivel: int = 5):
    db = SessionLocal()
    try:
        contagem_db = {}
        for area_enum in AreaConhecimento:
            contagem_db[area_enum.value] = db.query(Questao).filter(Questao.area == area_enum).count()
    except Exception:
        contagem_db = {}
    finally:
        db.close()

    por_topico = por_nivel * 3
    print("\n📋 PLANO DE GERAÇÃO EM 20 FASES POR CATEGORIA (48º EXAME OAB / FGV — INCREMENTAL)\n")
    print(
        f"{'Fase':<6} {'Disciplina':<38} {'Peso 1ªF':<9} {'Tópicos':<8} "
        f"{f'Meta ({por_topico}/tóp)':<14} {'Staging':<14} {'No Banco'}"
    )
    print("-" * 106)

    total_topicos_edital = 0
    total_meta = 0
    total_staging = 0
    total_banco = 0

    for idx, (disc, peso) in enumerate(FASES_ORDENADAS, start=1):
        qtd_topicos = sum(1 for t in TOPICOS_EDITAL_OAB if t["area"] == disc)
        meta = qtd_topicos * por_topico
        total_topicos_edital += qtd_topicos
        total_meta += meta

        arq = caminho_staging_fase(idx, disc)
        dados_st = carregar_staging_existente(arq)
        qtd_staging = len(dados_st.get("questoes", [])) if dados_st else 0
        total_staging += qtd_staging

        qtd_banco = contagem_db.get(disc, 0)
        total_banco += qtd_banco

        if qtd_staging == 0:
            st_str = "—"
        elif qtd_staging >= meta:
            st_str = f"{qtd_staging}/{meta} ✅"
        else:
            st_str = f"{qtd_staging}/{meta} ⏳"

        print(f"#{idx:02d}    {disc:<38} {peso:<9} {qtd_topicos:<8} {meta:<14} {st_str:<14} {qtd_banco} q.")

    print("-" * 106)
    print(
        f"TOTAIS: {total_topicos_edital} tópicos | Meta: {total_meta} questões "
        f"({por_nivel}F+{por_nivel}M+{por_nivel}D/tópico) | "
        f"Em Staging: {total_staging}/{total_meta} | No Banco: {total_banco}\n"
    )


class GerenciadorCheckpointFase:
    """
    Mantém o estado das questões de uma fase em memória com sincronização entre threads
    e grava atomicamente (.tmp + os.replace) no arquivo JSON de fases_staging a cada lote obtido.
    """

    def __init__(
        self,
        num_fase: int,
        disciplina: str,
        peso: int,
        topicos: list[dict],
        por_nivel: int,
        caminho: str,
        reset: bool = False,
    ):
        self.num_fase = num_fase
        self.disciplina = disciplina
        self.peso = peso
        self.topicos = topicos
        self.por_nivel = por_nivel
        self.caminho = caminho
        self.meta_por_topico = por_nivel * len(NIVEIS_ORDEM)
        self.meta_total = len(topicos) * self.meta_por_topico
        self._lock = threading.Lock()

        # Estrutura indexada: {nome_topico: {"facil": [...], "medio": [...], "dificil": [...]}}
        self.mapa: dict[str, dict[str, list[dict]]] = {
            t["nome"]: {n: [] for n in NIVEIS_ORDEM} for t in topicos
        }
        self.questoes_extras: list[dict] = []
        self.gerado_em = utc_now_iso()

        if not reset:
            self._carregar_existente()

    def _carregar_existente(self):
        existente = carregar_staging_existente(self.caminho)
        if not existente:
            return

        if existente.get("gerado_em"):
            self.gerado_em = existente["gerado_em"]

        carregadas = 0
        for q in existente.get("questoes", []):
            if not isinstance(q, dict) or not (q.get("enunciado") or "").strip():
                continue
            alts = q.get("alternativas") or []
            if len(alts) != 4 or sum(1 for a in alts if a.get("is_correta")) != 1:
                continue

            tops_q = q.get("topicos") or []
            top_principal = tops_q[0] if tops_q else ""
            nivel_q = (q.get("nivel") or "medio").lower()
            if nivel_q not in NIVEIS_ORDEM:
                nivel_q = "medio"

            if top_principal in self.mapa:
                bucket = self.mapa[top_principal][nivel_q]
                if not self._eh_duplicada(q, bucket):
                    bucket.append(q)
                    carregadas += 1
            else:
                self.questoes_extras.append(q)
                carregadas += 1

        if carregadas > 0:
            print(
                f"🔄 Checkpoint encontrado em {os.path.basename(self.caminho)}: "
                f"{carregadas}/{self.meta_total} questões já salvas serão reaproveitadas."
            )

    @staticmethod
    def _eh_duplicada(nova: dict, lista: list[dict]) -> bool:
        chave = (nova.get("enunciado") or "").strip()[:180].lower()
        return any((ex.get("enunciado") or "").strip()[:180].lower() == chave for ex in lista)

    def estado_topico(self, nome_topico: str) -> tuple[dict[str, int], list[str], list[dict]]:
        """Retorna contagem atual por nível, subtemas já usados e cópia das questões do tópico."""
        with self._lock:
            por_niv = self.mapa[nome_topico]
            contagens = {n: len(por_niv[n]) for n in NIVEIS_ORDEM}
            todas_topico = [q for n in NIVEIS_ORDEM for q in por_niv[n]]
            subtemas = [
                (q.get("vinheta") or (q.get("enunciado") or "")[:90]).strip()
                for q in todas_topico
                if (q.get("vinheta") or q.get("enunciado"))
            ]
            return contagens, subtemas, list(todas_topico)

    def registrar_lote(self, nome_topico: str, nivel: str, lote: list[dict]) -> int:
        """
        Adiciona novas questões sem duplicatas, persiste o arquivo JSON atomicamente
        em disco e retorna quantas questões foram efetivamente adicionadas neste lote.
        """
        adicionadas = 0
        with self._lock:
            por_niv = self.mapa[nome_topico]
            todas_topico = [q for n in NIVEIS_ORDEM for q in por_niv[n]]
            bucket = por_niv[nivel]

            for q in lote:
                if len(bucket) >= self.por_nivel:
                    break
                if self._eh_duplicada(q, todas_topico):
                    continue
                bucket.append(q)
                todas_topico.append(q)
                adicionadas += 1

            if adicionadas > 0:
                total_salvo, topicos_ok = self._persistir_atomico_locked()
                print(
                    f"   💾 [Checkpoint Fase {self.num_fase:02d}] +{adicionadas} q. ({nome_topico[:42]} | {nivel}) "
                    f"→ {total_salvo}/{self.meta_total} salvas ({topicos_ok}/{len(self.topicos)} tópicos completos)"
                )
        return adicionadas

    def persistir(self) -> tuple[int, int]:
        with self._lock:
            return self._persistir_atomico_locked()

    def _montar_payload_locked(self) -> tuple[dict, int]:
        todas_ordenadas: list[dict] = []
        progresso_topicos: dict[str, dict] = {}
        topicos_completos = 0

        for t in self.topicos:
            t_nome = t["nome"]
            por_niv = self.mapa[t_nome]
            c_facil = len(por_niv["facil"])
            c_medio = len(por_niv["medio"])
            c_dificil = len(por_niv["dificil"])
            c_total = c_facil + c_medio + c_dificil
            if c_total >= self.meta_por_topico:
                topicos_completos += 1

            progresso_topicos[t_nome] = {
                "facil": c_facil,
                "medio": c_medio,
                "dificil": c_dificil,
                "total": c_total,
                "meta": self.meta_por_topico,
            }
            for n in NIVEIS_ORDEM:
                todas_ordenadas.extend(por_niv[n])

        if self.questoes_extras:
            todas_ordenadas.extend(self.questoes_extras)

        dist_niveis = dict(Counter(q["nivel"] for q in todas_ordenadas))
        dist_gabaritos = dict(
            Counter(
                next((a["letra"] for a in q["alternativas"] if a.get("is_correta")), "?")
                for q in todas_ordenadas
            )
        )

        concluida = len(todas_ordenadas) >= self.meta_total and topicos_completos == len(self.topicos)
        payload = {
            "fase": self.num_fase,
            "disciplina": self.disciplina,
            "peso_prova_1_fase": self.peso,
            "status": "concluida" if concluida else "em_andamento",
            "gerado_em": self.gerado_em,
            "atualizado_em": utc_now_iso(),
            "meta_questoes": self.meta_total,
            "total_questoes": len(todas_ordenadas),
            "topicos_concluidos": topicos_completos,
            "total_topicos": len(self.topicos),
            "progresso_topicos": progresso_topicos,
            "distribuicao_niveis": dist_niveis,
            "distribuicao_gabaritos": dist_gabaritos,
            "questoes": todas_ordenadas,
        }
        return payload, topicos_completos

    def _persistir_atomico_locked(self) -> tuple[int, int]:
        os.makedirs(os.path.dirname(self.caminho), exist_ok=True)
        payload, topicos_completos = self._montar_payload_locked()
        tmp_path = f"{self.caminho}.tmp.{os.getpid()}.{threading.get_ident()}"
        try:
            with open(tmp_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp_path, self.caminho)
        finally:
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass
        return payload["total_questoes"], topicos_completos


def processar_topico_incremental(topico_dict: dict, por_nivel: int, checkpoint: GerenciadorCheckpointFase):
    """
    Processa os níveis FÁCIL -> MÉDIO -> DIFÍCIL de um tópico pulando o que já estiver
    no checkpoint e gravando cada lote obtido imediatamente em disco.
    """
    nome = topico_dict["nome"]
    area = topico_dict["area"]
    ementa = topico_dict["descricao"]

    contagens, subtemas_usados, _ = checkpoint.estado_topico(nome)
    if all(contagens[n] >= por_nivel for n in NIVEIS_ORDEM):
        print(f"⏭  [Completo no Checkpoint] '{nome}' ({sum(contagens.values())}/{por_nivel * 3} q.)")
        return

    agent = GeminiAgent(revisar_banca=True)

    for nivel in NIVEIS_ORDEM:
        contagens, subtemas_usados, _ = checkpoint.estado_topico(nome)
        faltam = por_nivel - contagens[nivel]
        if faltam <= 0:
            continue

        tentativas = 0
        while faltam > 0 and tentativas < 3:
            tentativas += 1
            lote = agent.scrape(
                topico=nome,
                max_questoes=faltam,
                nivel=nivel,
                area=area,
                ementa=ementa,
                evitar_subtemas=subtemas_usados if subtemas_usados else None,
            )
            if lote:
                checkpoint.registrar_lote(nome, nivel, lote)
            contagens, subtemas_usados, _ = checkpoint.estado_topico(nome)
            faltam = por_nivel - contagens[nivel]


def executar_geracao_fase(
    num_fase: int,
    por_nivel: int = 5,
    workers: int = 4,
    reset: bool = False,
) -> str:
    if not (1 <= num_fase <= len(FASES_ORDENADAS)):
        raise ValueError(f"Fase inválida: {num_fase}. Escolha entre 1 e {len(FASES_ORDENADAS)}.")

    disciplina, peso = FASES_ORDENADAS[num_fase - 1]
    topicos = [t for t in TOPICOS_EDITAL_OAB if t["area"] == disciplina]
    meta_total = len(topicos) * por_nivel * 3
    caminho = caminho_staging_fase(num_fase, disciplina)

    print(f"\n======================================================================")
    print(f"⚖️  FASE {num_fase:02d}/{len(FASES_ORDENADAS)} — {disciplina.upper()} (Peso {peso} na 1ª Fase)")
    print(
        f"   Tópicos: {len(topicos)} | Meta: {meta_total} questões "
        f"({por_nivel} fáceis + {por_nivel} médias + {por_nivel} difíceis/tópico)"
    )
    print(f"   Modo: STAGING INCREMENTAL ATÔMICO ({os.path.basename(caminho)})")
    print(f"======================================================================\n")

    checkpoint = GerenciadorCheckpointFase(
        num_fase=num_fase,
        disciplina=disciplina,
        peso=peso,
        topicos=topicos,
        por_nivel=por_nivel,
        caminho=caminho,
        reset=reset,
    )

    # Garante que o arquivo de staging já apareça imediatamente na pasta fases_staging/
    total_inicial, topicos_iniciais = checkpoint.persistir()
    if total_inicial >= meta_total and topicos_iniciais == len(topicos):
        print(
            f"✅ Fase {num_fase:02d} ({disciplina}) já está 100% concluída em staging "
            f"({total_inicial}/{meta_total} questões). Use --reset-fase se quiser regerar."
        )
        return caminho

    max_w = max(1, min(workers, len(topicos)))
    executor = concurrent.futures.ThreadPoolExecutor(max_workers=max_w)
    futures = [executor.submit(processar_topico_incremental, t, por_nivel, checkpoint) for t in topicos]
    try:
        for fut in concurrent.futures.as_completed(futures):
            fut.result()
    except KeyboardInterrupt:
        print("\n⚠️ Interrupção recebida (Ctrl+C)! Cancelando tarefas pendentes...")
        executor.shutdown(wait=False, cancel_futures=True)
        total_parcial, _ = checkpoint.persistir()
        print(
            f"💾 Progresso preservado com segurança em {caminho} ({total_parcial}/{meta_total} questões). "
            f"Rode o mesmo comando para retomar exatamente de onde parou."
        )
        raise
    finally:
        executor.shutdown(wait=False)

    total_final, topicos_finais = checkpoint.persistir()
    dados_finais = carregar_staging_existente(caminho) or {}
    status_icone = "✅" if total_final >= meta_total else "⏳"

    print(f"\n{status_icone} Fase {num_fase:02d} ({disciplina}) salva em STAGING!")
    print(f"   Arquivo: {caminho}")
    print(f"   Total: {total_final}/{meta_total} questões ({topicos_finais}/{len(topicos)} tópicos completos)")
    print(f"   Por nível: {dados_finais.get('distribuicao_niveis', {})}")
    print(f"   Distribuição de gabaritos (A/B/C/D): {dados_finais.get('distribuicao_gabaritos', {})}")
    return caminho


def aprovar_fase(num_fase: int, por_nivel: int = 5, permitir_parcial: bool = False):
    if not (1 <= num_fase <= len(FASES_ORDENADAS)):
        raise ValueError(f"Fase inválida: {num_fase}.")
    disciplina, _ = FASES_ORDENADAS[num_fase - 1]
    topicos = [t for t in TOPICOS_EDITAL_OAB if t["area"] == disciplina]
    meta_total = len(topicos) * por_nivel * 3
    caminho = caminho_staging_fase(num_fase, disciplina)

    payload = carregar_staging_existente(caminho)
    if not payload:
        print(f"❌ Arquivo de staging não encontrado ou inválido: {caminho}. Gere a fase primeiro sem --aprovar.")
        return

    questoes = payload.get("questoes", [])
    if len(questoes) < meta_total and not permitir_parcial:
        print(
            f"⚠️ Fase {num_fase:02d} ({disciplina}) ainda está parcial em staging ({len(questoes)}/{meta_total} questões). "
            f"Conclua a geração com '--fase {num_fase}' ou passe '--aprovar-parcial' para gravar o lote atual."
        )
        return

    print(f"💾 Gravando {len(questoes)} questões da Fase {num_fase:02d} ({disciplina}) no banco de dados...")
    init_db()
    salvos = salvar_questoes(questoes)
    print(f"🎉 {salvos} novas questões gravadas no banco com sucesso!")


def main():
    parser = argparse.ArgumentParser(
        description="Gerador Incremental em 20 Fases por Categoria — OAB 48º Exame (FGV)"
    )
    parser.add_argument("--listar", action="store_true", help="Lista todas as 20 fases e seu progresso incremental")
    parser.add_argument("--fase", type=int, default=0, help="Número da fase inicial (1 a 20)")
    parser.add_argument(
        "--ate-fase",
        type=int,
        default=0,
        help="Opcional: executa em sequência da --fase até --ate-fase (ex: --fase 2 --ate-fase 6)",
    )
    parser.add_argument(
        "--por-nivel",
        type=int,
        default=5,
        help="Questões por nível em cada tópico (padrão: 5 -> 15/tópico)",
    )
    parser.add_argument("--workers", type=int, default=4, help="Tópicos processados em paralelo por fase")
    parser.add_argument(
        "--reset-fase",
        action="store_true",
        help="Ignora o checkpoint existente da(s) fase(s) alvo e regera do zero",
    )
    parser.add_argument("--aprovar", action="store_true", help="Grava no banco MySQL o staging da(s) fase(s) alvo")
    parser.add_argument(
        "--aprovar-parcial",
        action="store_true",
        help="Permite gravar no banco uma fase cujo staging ainda esteja parcial",
    )
    args = parser.parse_args()

    if args.listar or not args.fase:
        listar_fases(por_nivel=args.por_nivel)
        return

    fase_ini = args.fase
    fase_fim = args.ate_fase if args.ate_fase else args.fase
    if fase_fim < fase_ini:
        raise ValueError("--ate-fase deve ser maior ou igual a --fase.")

    for num_f in range(fase_ini, fase_fim + 1):
        if args.aprovar or args.aprovar_parcial:
            aprovar_fase(
                num_f,
                por_nivel=args.por_nivel,
                permitir_parcial=args.aprovar_parcial,
            )
        else:
            executar_geracao_fase(
                num_f,
                por_nivel=args.por_nivel,
                workers=args.workers,
                reset=args.reset_fase,
            )


if __name__ == "__main__":
    main()
