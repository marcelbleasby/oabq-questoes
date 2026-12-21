const express = require('express');
const cors = require('cors');
const { sequelize, Questao, Alternativa, Topico, Referencia, QuestaoTopico } = require('./db');
const { Op } = require('sequelize');

const app = express();
app.use(cors());
app.use(express.json());

// Serve the SPA from 'public' folder
app.use(express.static('public'));

const EDITAL_OAB = {
    exame: '48º Exame de Ordem Unificado',
    banca: 'FGV (Fundação Getulio Vargas)',
    data_publicacao: '2026-09-21',
    data_prova_objetiva: '2027-01-10',
    total_questoes_objetiva: 80,
    alternativas_por_questao: 4,
    url_edital: 'https://s.oab.org.br/arquivos/2026/09/fb43fb37-838e-4d33-a863-99fa1f98b921.pdf'
};

// Faixas oficiais das 80 questões no Caderno Tipo 1 (Branca) da 1ª Fase OAB/FGV
const CADERNO_1_FASE_OAB = [
    { ini: 1, fim: 8, area: 'Ética e Estatuto da OAB' },
    { ini: 9, fim: 10, area: 'Filosofia do Direito' },
    { ini: 11, fim: 16, area: 'Direito Constitucional' },
    { ini: 17, fim: 18, area: 'Direitos Humanos' },
    { ini: 19, fim: 20, area: 'Direito Eleitoral' },
    { ini: 21, fim: 22, area: 'Direito Internacional' },
    { ini: 23, fim: 24, area: 'Direito Financeiro' },
    { ini: 25, fim: 29, area: 'Direito Tributário' },
    { ini: 30, fim: 34, area: 'Direito Administrativo' },
    { ini: 35, fim: 36, area: 'Direito Ambiental' },
    { ini: 37, fim: 42, area: 'Direito Civil' },
    { ini: 43, fim: 44, area: 'Direito da Criança e do Adolescente' },
    { ini: 45, fim: 46, area: 'Direito do Consumidor' },
    { ini: 47, fim: 50, area: 'Direito Empresarial' },
    { ini: 51, fim: 56, area: 'Direito Processual Civil' },
    { ini: 57, fim: 62, area: 'Direito Penal' },
    { ini: 63, fim: 68, area: 'Direito Processual Penal' },
    { ini: 69, fim: 70, area: 'Direito Previdenciário' },
    { ini: 71, fim: 75, area: 'Direito do Trabalho' },
    { ini: 76, fim: 80, area: 'Direito Processual do Trabalho' }
];

// Hash 32-bit xmur3 + PRNG determinístico sfc32 para reprodutibilidade exata por seed
function xmur3(str) {
    let h = 1779033703 ^ str.length;
    for (let i = 0; i < str.length; i++) {
        h = Math.imul(h ^ str.charCodeAt(i), 3432918353);
        h = (h << 13) | (h >>> 19);
    }
    return function () {
        h = Math.imul(h ^ (h >>> 16), 2246822507);
        h = Math.imul(h ^ (h >>> 13), 3266489909);
        return (h ^= h >>> 16) >>> 0;
    };
}

function sfc32(a, b, c, d) {
    return function () {
        a >>>= 0; b >>>= 0; c >>>= 0; d >>>= 0;
        let t = (a + b) | 0;
        a = b ^ (b >>> 9);
        b = (c + (c << 3)) | 0;
        c = (c << 21) | (c >>> 11);
        d = (d + 1) | 0;
        t = (t + d) | 0;
        c = (c + t) | 0;
        return (t >>> 0) / 4294967296;
    };
}

function createSeededRng(seedKey) {
    const seedFn = xmur3(seedKey);
    return sfc32(seedFn(), seedFn(), seedFn(), seedFn());
}

function seededShuffle(items, rng) {
    const copy = items.slice();
    for (let i = copy.length - 1; i > 0; i--) {
        const j = Math.floor(rng() * (i + 1));
        const tmp = copy[i];
        copy[i] = copy[j];
        copy[j] = tmp;
    }
    return copy;
}

function gerarCodigoSeedAleatorio() {
    const alphabet = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
    let code = 'OAB48-';
    for (let i = 0; i < 6; i++) {
        code += alphabet[Math.floor(Math.random() * alphabet.length)];
    }
    return code;
}

function calcularAssinaturaCaderno(ids) {
    const hashFn = xmur3(ids.join(','));
    return hashFn().toString(16).toUpperCase().padStart(8, '0');
}

// Ordem oficial das 20 Fases por Peso na 1ª Fase OAB/FGV
const ORDEM_20_FASES = [
    { fase: 1, area: 'Ética e Estatuto da OAB', peso: 8 },
    { fase: 2, area: 'Direito Constitucional', peso: 6 },
    { fase: 3, area: 'Direito Civil', peso: 6 },
    { fase: 4, area: 'Direito Processual Civil', peso: 6 },
    { fase: 5, area: 'Direito Penal', peso: 6 },
    { fase: 6, area: 'Direito Processual Penal', peso: 6 },
    { fase: 7, area: 'Direito Tributário', peso: 5 },
    { fase: 8, area: 'Direito Administrativo', peso: 5 },
    { fase: 9, area: 'Direito do Trabalho', peso: 5 },
    { fase: 10, area: 'Direito Processual do Trabalho', peso: 5 },
    { fase: 11, area: 'Direito Empresarial', peso: 4 },
    { fase: 12, area: 'Filosofia do Direito', peso: 2 },
    { fase: 13, area: 'Direitos Humanos', peso: 2 },
    { fase: 14, area: 'Direito Eleitoral', peso: 2 },
    { fase: 15, area: 'Direito Internacional', peso: 2 },
    { fase: 16, area: 'Direito Financeiro', peso: 2 },
    { fase: 17, area: 'Direito Ambiental', peso: 2 },
    { fase: 18, area: 'Direito da Criança e do Adolescente', peso: 2 },
    { fase: 19, area: 'Direito do Consumidor', peso: 2 },
    { fase: 20, area: 'Direito Previdenciário', peso: 2 }
];

app.get('/api', (req, res) => {
    res.json({
        message: 'OABQ API — 48º Exame de Ordem Unificado (FGV) rodando no Node.js!',
        edital: EDITAL_OAB
    });
});

app.get('/api/edital', (req, res) => {
    res.json(EDITAL_OAB);
});

app.get('/api/health', (req, res) => {
    res.json({
        status: 'ok',
        projeto: 'OABQ — FGV 48º Exame de Ordem',
        db_host: process.env.DB_HOST || '(not set — using fallback)',
        db_user: process.env.DB_USER || '(not set)',
        db_name: process.env.DB_NAME || '(not set)',
        node_env: process.env.NODE_ENV || 'development'
    });
});

// GET /api/categorias - Resumo das 20 Fases/Categorias com contagens de questões e tópicos
app.get('/api/categorias', async (req, res) => {
    try {
        const [contagensQuestoes, contagensTopicos] = await Promise.all([
            Questao.findAll({
                attributes: ['area', [sequelize.fn('COUNT', sequelize.col('id')), 'total']],
                group: ['area'],
                raw: true
            }),
            Topico.findAll({
                attributes: ['area', [sequelize.fn('COUNT', sequelize.col('id')), 'topicos']],
                group: ['area'],
                raw: true
            })
        ]);

        const mapQuestoes = {};
        contagensQuestoes.forEach(row => {
            mapQuestoes[row.area] = Number(row.total) || 0;
        });

        const mapTopicos = {};
        contagensTopicos.forEach(row => {
            mapTopicos[row.area] = Number(row.topicos) || 0;
        });

        const categorias = ORDEM_20_FASES.map(item => ({
            fase: item.fase,
            area: item.area,
            peso: item.peso,
            topicos: mapTopicos[item.area] || 0,
            total_questoes: mapQuestoes[item.area] || 0
        }));

        res.json(categorias);
    } catch (error) {
        console.error('Erro ao buscar categorias:', error);
        res.status(500).json({ error: 'Erro ao carregar categorias', detail: error.message });
    }
});

// GET /api/topicos - Listar disciplinas e os 88 tópicos granulares do Edital
app.get('/api/topicos', async (req, res) => {
    try {
        const where = {};
        if (req.query.area) {
            where.area = req.query.area;
        }
        const topicos = await Topico.findAll({
            where,
            order: [['area', 'ASC'], ['id', 'ASC']]
        });
        res.json(topicos);
    } catch (error) {
        console.error('Erro ao buscar tópicos:', error);
        res.status(500).json({ error: 'Erro ao carregar tópicos', detail: error.message });
    }
});

// GET /api/questoes - Listar questões OAB/FGV (paginação server-side, busca e filtros)
app.get('/api/questoes', async (req, res) => {
    try {
        const page = Math.max(1, parseInt(req.query.pagina, 10) || 1);
        const perPage = Math.min(200, Math.max(1, parseInt(req.query.por_pagina, 10) || 20));
        const search = (req.query.q || '').trim();
        const area = (req.query.area || '').trim();
        const nivel = (req.query.nivel || '').trim().toLowerCase();
        const topicoId = parseInt(req.query.topico, 10) || null;

        const andConditions = [];
        if (search) {
            andConditions.push({
                [Op.or]: [
                    { enunciado: { [Op.like]: `%${search}%` } },
                    { vinheta: { [Op.like]: `%${search}%` } },
                    { comentario: { [Op.like]: `%${search}%` } },
                    { area: { [Op.like]: `%${search}%` } },
                    { fonte: { [Op.like]: `%${search}%` } }
                ]
            });
        }
        if (area) {
            andConditions.push({ area });
        }
        if (nivel) {
            andConditions.push({ nivel });
        }

        const whereCondition = andConditions.length > 0 ? { [Op.and]: andConditions } : {};
        const topicoInclude = {
            model: Topico,
            as: 'topicos',
            through: { attributes: [] }
        };
        if (topicoId) {
            topicoInclude.where = { id: topicoId };
            topicoInclude.required = true;
        }

        const offset = (page - 1) * perPage;

        const [result, totalGeral, statFaceis, statMedias, statDificeis, statTopicos] = await Promise.all([
            Questao.findAndCountAll({
                where: whereCondition,
                include: [
                    { model: Alternativa, as: 'alternativas', separate: true, order: [['letra', 'ASC']] },
                    topicoInclude,
                    { model: Referencia, as: 'referencias', separate: true }
                ],
                order: [
                    ['id', 'DESC']
                ],
                limit: perPage,
                offset: offset,
                distinct: true
            }),
            Questao.count(),
            Questao.count({ where: { nivel: 'facil' } }),
            Questao.count({ where: { nivel: 'medio' } }),
            Questao.count({ where: { nivel: 'dificil' } }),
            Topico.count()
        ]);

        res.json({
            questoes: result.rows,
            total: result.count,
            pages: Math.max(1, Math.ceil(result.count / perPage)),
            current_page: page,
            per_page: perPage,
            stats: {
                total: totalGeral,
                faceis: statFaceis,
                medias: statMedias,
                dificeis: statDificeis,
                topicos: statTopicos,
                disciplinas: 20
            }
        });
    } catch (error) {
        console.error('Erro ao puxar questões:', error);
        res.status(500).json({ error: 'Erro interno no servidor', detail: error.message });
    }
});

// GET /api/simulado - Monta um Simulado determinístico de 80 questões por Seed (Caderno Tipo 1 FGV)
app.get('/api/simulado', async (req, res) => {
    try {
        const rawSeed = String(req.query.seed || '').trim();
        const seed = rawSeed ? rawSeed.toUpperCase() : gerarCodigoSeedAleatorio();
        const nivelRaw = String(req.query.nivel || 'misto').trim().toLowerCase();
        const nivel = ['misto', 'todos', 'facil', 'medio', 'dificil'].includes(nivelRaw) ? nivelRaw : 'misto';

        const rng = createSeededRng(`${seed}::${nivel}`);

        const [poolQuestoes, vinculosTopicos] = await Promise.all([
            Questao.findAll({
                attributes: ['id', 'area', 'nivel'],
                order: [['id', 'ASC']],
                raw: true
            }),
            QuestaoTopico.findAll({
                attributes: ['questao_id', 'topico_id'],
                order: [['questao_id', 'ASC'], ['topico_id', 'ASC']],
                raw: true
            })
        ]);

        const topicoPorQuestao = new Map();
        for (const row of vinculosTopicos) {
            if (!topicoPorQuestao.has(row.questao_id)) {
                topicoPorQuestao.set(row.questao_id, row.topico_id);
            }
        }

        const porArea = new Map();
        for (const q of poolQuestoes) {
            const lista = porArea.get(q.area);
            const item = {
                id: q.id,
                nivel: String(q.nivel || 'medio').toLowerCase(),
                topico_id: topicoPorQuestao.get(q.id) || 0
            };
            if (lista) {
                lista.push(item);
            } else {
                porArea.set(q.area, [item]);
            }
        }

        // Vetor determinístico de 80 slots de dificuldade
        let vetorNiveis;
        if (nivel === 'misto') {
            const base80 = [
                ...Array(20).fill('facil'),
                ...Array(40).fill('medio'),
                ...Array(20).fill('dificil')
            ];
            vetorNiveis = seededShuffle(base80, rng);
        } else if (nivel === 'todos') {
            vetorNiveis = Array(80).fill(null);
        } else {
            vetorNiveis = Array(80).fill(nivel);
        }

        const idsEscolhidos = [];

        for (const faixa of CADERNO_1_FASE_OAB) {
            const qtdNecessaria = faixa.fim - faixa.ini + 1;
            const candidatas = porArea.get(faixa.area) || [];
            const metasFaixa = vetorNiveis.slice(faixa.ini - 1, faixa.fim);

            // Agrupa por tópico em ordem canônica e embaralha deterministicamente
            const mapaTopicos = new Map();
            for (const c of candidatas) {
                if (!mapaTopicos.has(c.topico_id)) {
                    mapaTopicos.set(c.topico_id, []);
                }
                mapaTopicos.get(c.topico_id).push(c);
            }

            const chavesOrdenadas = Array.from(mapaTopicos.keys()).sort((a, b) => a - b);
            const buckets = new Map();
            for (const k of chavesOrdenadas) {
                buckets.set(k, seededShuffle(mapaTopicos.get(k), rng));
            }
            const ordemTopicos = seededShuffle(chavesOrdenadas, rng);
            const usoPorTopico = new Map(ordemTopicos.map(k => [k, 0]));
            const escolhidasSet = new Set();
            const escolhidasFaixa = [];

            for (let slot = 0; slot < qtdNecessaria; slot++) {
                const alvoNivel = metasFaixa[slot];
                // Prioriza tópicos menos usados nesta disciplina para máxima cobertura temática
                const topicosPriorizados = ordemTopicos.toSorted(
                    (a, b) => (usoPorTopico.get(a) - usoPorTopico.get(b))
                );

                let escolhida = null;

                // Passagem 1: busca tópico menos usado que tenha o nível desejado
                for (const tKey of topicosPriorizados) {
                    const listaT = buckets.get(tKey) || [];
                    const achada = listaT.find(
                        item => !escolhidasSet.has(item.id) && (!alvoNivel || item.nivel === alvoNivel)
                    );
                    if (achada) {
                        escolhida = achada;
                        break;
                    }
                }

                // Passagem 2 (fallback): qualquer nível disponível no tópico menos usado
                if (!escolhida) {
                    for (const tKey of topicosPriorizados) {
                        const listaT = buckets.get(tKey) || [];
                        const achada = listaT.find(item => !escolhidasSet.has(item.id));
                        if (achada) {
                            escolhida = achada;
                            break;
                        }
                    }
                }

                if (escolhida) {
                    escolhidasSet.add(escolhida.id);
                    escolhidasFaixa.push(escolhida.id);
                    usoPorTopico.set(
                        escolhida.topico_id,
                        (usoPorTopico.get(escolhida.topico_id) || 0) + 1
                    );
                }
            }

            idsEscolhidos.push(...seededShuffle(escolhidasFaixa, rng));
        }

        const questoesRows = await Questao.findAll({
            where: { id: idsEscolhidos },
            include: [
                { model: Alternativa, as: 'alternativas', separate: true, order: [['letra', 'ASC']] },
                { model: Topico, as: 'topicos', through: { attributes: [] } },
                { model: Referencia, as: 'referencias', separate: true }
            ]
        });

        const porId = new Map(questoesRows.map(q => [q.id, q.toJSON()]));
        const distNiveis = { facil: 0, medio: 0, dificil: 0 };
        const questoesOrdenadas = [];

        idsEscolhidos.forEach((id, idx) => {
            const q = porId.get(id);
            if (!q) return;
            const niv = String(q.nivel || 'medio').toLowerCase();
            if (Object.hasOwn(distNiveis, niv)) {
                distNiveis[niv] += 1;
            }
            questoesOrdenadas.push({
                ...q,
                numero_caderno: idx + 1
            });
        });

        res.json({
            seed,
            nivel,
            assinatura: calcularAssinaturaCaderno(idsEscolhidos),
            total: questoesOrdenadas.length,
            aprovacao_minima: 40,
            duracao_segundos: 5 * 3600,
            distribuicao_niveis: distNiveis,
            faixas_caderno: CADERNO_1_FASE_OAB,
            questoes: questoesOrdenadas
        });
    } catch (error) {
        console.error('Erro ao montar simulado:', error);
        res.status(500).json({ error: 'Erro ao montar simulado por seed', detail: error.message });
    }
});

// GET /api/questoes/:id - Obter detalhes de UMA questão
app.get('/api/questoes/:id', async (req, res) => {
    try {
        const questao = await Questao.findByPk(req.params.id, {
            include: [
                { model: Alternativa, as: 'alternativas', separate: true, order: [['letra', 'ASC']] },
                { model: Topico, as: 'topicos', through: { attributes: [] } },
                { model: Referencia, as: 'referencias', separate: true }
            ]
        });

        if (!questao) {
            return res.status(404).json({ error: 'Questão não encontrada' });
        }
        res.json(questao);
    } catch (error) {
        console.error('Erro ao puxar questão por ID:', error);
        res.status(500).json({ error: 'Erro interno no servidor', detail: error.message });
    }
});

// DELETE /api/questoes/:id - Deletar a questão com limpeza transacional segura
app.delete('/api/questoes/:id', async (req, res) => {
    const t = await sequelize.transaction();
    try {
        const questao = await Questao.findByPk(req.params.id, { transaction: t });
        if (!questao) {
            await t.rollback();
            return res.status(404).json({ error: 'Questão não encontrada' });
        }
        await QuestaoTopico.destroy({ where: { questao_id: questao.id }, transaction: t });
        await Alternativa.destroy({ where: { questao_id: questao.id }, transaction: t });
        await Referencia.destroy({ where: { questao_id: questao.id }, transaction: t });
        await questao.destroy({ transaction: t });
        await t.commit();
        res.json({ message: 'Apagada com sucesso' });
    } catch (error) {
        await t.rollback();
        console.error('Erro ao deletar questão:', error);
        res.status(500).json({ error: 'Erro ao deletar questão', detail: error.message });
    }
});

sequelize.authenticate().then(() => {
    console.log('✅ Conexão com banco de dados estabelecida com sucesso!');
    console.log(`   Host: ${process.env.DB_HOST}`);
    console.log(`   User: ${process.env.DB_USER}`);
    console.log(`   DB:   ${process.env.DB_NAME}`);
    return sequelize.sync({ alter: false });
}).then(() => {
    console.log('Database sincronizado!');
}).catch((err) => {
    console.error('❌ Falha ao conectar com o banco:', err.message);
});

const PORT = process.env.PORT || 3000;
if (require.main === module) {
    const server = app.listen(PORT, (err) => {
        if (err) {
            console.error(`❌ Erro ao iniciar na porta ${PORT}:`, err.message);
            process.exit(1);
        }
        console.log(`🚀 Servidor OABQ (FGV) rodando em http://localhost:${PORT}`);
    });
    server.on('error', (err) => {
        console.error(`❌ Erro no servidor HTTP (porta ${PORT}):`, err.message);
        process.exit(1);
    });
}

module.exports = app;
