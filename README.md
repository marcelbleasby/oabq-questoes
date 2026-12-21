# OABQ — Banco e Gerador de Questões OAB (Banca FGV · 48º Exame)

Sistema web e pipeline de geração de questões inéditas para a **1ª Fase do Exame de Ordem Unificado da OAB**, estruturado conforme o **Edital do 48º Exame de Ordem Unificado (FGV, 21/09/2026)**:
- **Edital oficial:** https://s.oab.org.br/arquivos/2026/09/fb43fb37-838e-4d33-a863-99fa1f98b921.pdf
- **Formato oficial (item 3.4.1.4):** Casos práticos / situações-problema no estilo FGV com **4 alternativas (`A`, `B`, `C` e `D`)** e uma única resposta correta.
- **Cobertura completa:** 20 disciplinas da 1ª Fase (80 questões, mínimo de 15% em Ética/EAOAB, Direitos Humanos e Filosofia do Direito — item 3.4.1.1) e 88 tópicos programáticos granulares extraídos do Edital (meta de 1.320 questões inéditas em 20 fases).
- **Rigor normativo:** Corte legislativo na data de publicação do Edital (21/09/2026 — item 3.6.14.4) e jurisprudência pacificada/vinculante dos Tribunais Superiores (item 3.4.1.2).

---

## 🚀 Setup Rápido

### 1. Instalar dependências
```bash
pip install -r requirements.txt
npm install
```

### 2. Popular tópicos do 48º Exame e questões exemplo
```bash
# Inserir tópicos e questões exemplo (mantendo dados existentes)
python3 seeds.py

# Ou limpar o banco e repopular apenas com OAB/FGV
python3 seeds.py --reset
```

### 3. Iniciar interface web

**Opção A — Node.js + Express SPA (porta 3000 / Hostinger MySQL):**
```bash
npm start
# Acesse: http://localhost:3000
```

**Opção B — Python + Flask (porta 5001, com cadastro/edição manual de questões):**
```bash
python3 app.py
# Acesse: http://localhost:5001
```

---

## 🤖 Geração de Questões Inéditas FGV/OAB (Google Gemini)

Configure `GEMINI_API_KEY` no arquivo `.env` e utilize os comandos abaixo:

```bash
# Plano de geração em 20 fases (salvamento incremental atômico em fases_staging/ + retomada automática)
python3 gerar_fase.py --listar
python3 gerar_fase.py --fase 2
python3 gerar_fase.py --fase 2 --ate-fase 6
python3 gerar_fase.py --fase 1 --aprovar

# Completar disciplinas até uma meta total (ex: 100 questões/disciplina).
# O déficit é distribuído entre tópicos × níveis (slots com menos questões primeiro);
# cada chamada ao agente pede no máximo --lote-max questões (padrão 5).
python3 gerar_fase.py --listar --meta-disciplina 100
python3 gerar_fase.py --fase 12 --ate-fase 20 --meta-disciplina 100
python3 gerar_fase.py --fase 12 --aprovar --meta-disciplina 100

# Propagar ao banco correções feitas no staging de questões JÁ gravadas
# (enunciado, comentário, alternativas, referências). Sem --confirmar é só dry-run.
python3 gerar_fase.py --sincronizar                 # todas as fases, dry-run
python3 gerar_fase.py --sincronizar --fase 7 --confirmar

# Listar todas as 20 disciplinas e os 88 tópicos do 48º Exame OAB
python3 scraper/run_scraper.py --list-topicos

# Gerar questões para um tópico específico (dry-run sem gravar no banco)
python3 scraper/run_scraper.py --source gemini --topico "Controle de Constitucionalidade e Súmula Vinculante" --nivel medio --max 3 --dry-run

# Gerar questões para todos os tópicos de uma disciplina específica
python3 scraper/run_scraper.py --source gemini --area "Ética e Estatuto da OAB" --nivel medio --max 3

# Gerar um Simulado completo de 80 questões na proporção oficial da 1ª Fase FGV/OAB
python3 gerar_simulado_oab.py --nivel misto

# Gerar lotes por nível de dificuldade (com filtro opcional --area)
python3 gerar_faceis.py --max 5
python3 gerar_medias.py --max 5
python3 gerar_dificeis.py --max 5

# Extrair todas as 80 questões de um caderno oficial de 1ª Fase da FGV (PDF em 2 colunas)
python3 scraper/run_scraper.py --source fgv_pdf \
  --topico "https://s.oab.org.br/arquivos/2026/09/7d502f11-d906-4378-bd43-27e0c854b981.pdf" \
  --gabarito "<URL_OU_ARQUIVO_DO_GABARITO>" --max 80
```

---

## 📊 Distribuição das 20 Disciplinas na 1ª Fase (80 Questões)

| # | Disciplina | Questões na Prova |
|---|------------|-------------------|
| 1 | Ética e Estatuto da OAB | 8 |
| 2 | Filosofia do Direito | 2 |
| 3 | Direito Constitucional | 6 |
| 4 | Direitos Humanos | 2 |
| 5 | Direito Eleitoral | 2 |
| 6 | Direito Internacional | 2 |
| 7 | Direito Financeiro | 2 |
| 8 | Direito Tributário | 5 |
| 9 | Direito Administrativo | 5 |
| 10 | Direito Ambiental | 2 |
| 11 | Direito Civil | 6 |
| 12 | Direito da Criança e do Adolescente | 2 |
| 13 | Direito do Consumidor | 2 |
| 14 | Direito Empresarial | 4 |
| 15 | Direito Processual Civil | 6 |
| 16 | Direito Penal | 6 |
| 17 | Direito Processual Penal | 6 |
| 18 | Direito Previdenciário | 2 |
| 19 | Direito do Trabalho | 5 |
| 20 | Direito Processual do Trabalho | 5 |
