// ── Estado: Caderno de Questões ──────────────────────────────────────────────
let pageQuestions = [];
let allTopicos = [];
let allCategorias = [];
let currentPage = 1;
let totalPages = 1;
let totalFiltered = 0;
let totalGeralStats = 0;
let currentDetailIndex = -1;
const PER_PAGE = 20;
let searchTimeout = null;
let activeAbortController = null;
let lastTriggerButton = null;
let pendingDeleteId = null;

const BASE_TITLE = 'OABQ — Caderno de Questões e Simulado OAB (48º Exame FGV)';
// Chaves antigas (somente leitura, para migração) e rascunhos por simulado
const DRAFT_STORAGE_KEY = 'oabq_simulado_draft_v1';
const HISTORY_STORAGE_KEY = 'oabq_simulado_history_v1';
const DRAFTS_STORAGE_KEY = 'oabq_simulado_drafts_v2';
const THEME_STORAGE_KEY = 'oabq_theme';
const PROGRESS_STORAGE_KEY = 'oabq_progresso_v1';
const prefersReducedMotion = () =>
    window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

// ── Estado: Simulado de 80 Questões por Seed ─────────────────────────────────
let simData = null;
let simMapFilter = 'all'; // 'all' | 'blank' | 'flagged' | 'wrong' | 'correct'
let simState = {
    seed: '',
    nivel: 'misto',
    modo: 'prova',
    currentIndex: 0,
    answers: {},
    eliminated: {},
    flagged: {},
    elapsedSeconds: 0,
    timerPaused: false,
    finished: false
};
let simTimerInterval = null;
let pendingSimDialogAction = null;

// ── Utilitários ──────────────────────────────────────────────────────────────
function escapeHtml(value) {
    return String(value ?? '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
}

function svgIcon(name, extraClass = '') {
    const cls = extraClass ? `icon-svg ${extraClass}` : 'icon-svg';
    return `<svg class="${cls}" aria-hidden="true"><use href="#ico-${name}"/></svg>`;
}

function formatNivel(nivel) {
    const map = {
        facil: 'Fácil',
        medio: 'Médio',
        dificil: 'Difícil',
        misto: 'Padrão FGV (misto)',
        todos: 'Todos os níveis'
    };
    const key = String(nivel || '').toLowerCase();
    return map[key] || nivel || '—';
}

function formatNumber(n) {
    const num = Number(n);
    return Number.isFinite(num) ? num.toLocaleString('pt-BR') : String(n ?? '—');
}

function formatClock(totalSecs) {
    const secs = Math.max(0, Math.floor(totalSecs));
    const h = Math.floor(secs / 3600);
    const m = Math.floor((secs % 3600) / 60);
    const s = secs % 60;
    return [h, m, s].map(v => String(v).padStart(2, '0')).join(':');
}

function normalizeSeedInput(raw) {
    return String(raw || '')
        .trim()
        .replace(/\s+/g, '-')
        .toUpperCase();
}

function renderParagraphs(text) {
    const blocks = String(text || '')
        .split(/\n{2,}/)
        .map(p => p.trim())
        .filter(Boolean);
    if (blocks.length === 0) return '<p></p>';
    return blocks
        .map(p => `<p>${escapeHtml(p).replace(/\n/g, '<br>')}</p>`)
        .join('');
}

function generateClientSeed() {
    const alphabet = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
    let code = 'OAB48-';
    for (let i = 0; i < 6; i++) {
        code += alphabet[Math.floor(Math.random() * alphabet.length)];
    }
    return code;
}

// ── Progresso Pessoal do Estudante (localStorage) ────────────────────────────
function readProgress() {
    try {
        const raw = localStorage.getItem(PROGRESS_STORAGE_KEY);
        const data = raw ? JSON.parse(raw) : {};
        return data && typeof data === 'object' && !Array.isArray(data) ? data : {};
    } catch (_) {
        return {};
    }
}

function recordProgress(questaoId, letra, acertou) {
    try {
        const data = readProgress();
        data[String(questaoId)] = { letra, acertou: Boolean(acertou), em: Date.now() };
        localStorage.setItem(PROGRESS_STORAGE_KEY, JSON.stringify(data));
    } catch (_) {}
    updateProgressLedger();
}

function updateProgressLedger() {
    const wrap = document.getElementById('ledger-progress');
    if (!wrap) return;
    const entries = Object.values(readProgress());
    if (entries.length === 0) {
        wrap.hidden = true;
        return;
    }
    const acertos = entries.filter(e => e.acertou).length;
    document.getElementById('stat-resolvidas').textContent = formatNumber(entries.length);
    document.getElementById('stat-aproveitamento').textContent =
        `${Math.round((acertos / entries.length) * 100)}%`;
    wrap.hidden = false;
}

function progressChipHtml(questaoId) {
    const p = readProgress()[String(questaoId)];
    if (!p) return '';
    return p.acertou
        ? `<span class="status-chip status-chip-ok">${svgIcon('check-circle', 'icon-svg-sm')}Você acertou</span>`
        : `<span class="status-chip status-chip-err">${svgIcon('x-circle', 'icon-svg-sm')}Você errou</span>`;
}

// ── Tema de Leitura (Caderno Claro <-> Leitura Noturna) ──────────────────────
function applyTheme(theme) {
    const resolved = theme === 'dark' ? 'dark' : 'light';
    document.documentElement.setAttribute('data-theme', resolved);
    const btn = document.getElementById('btn-theme-toggle');
    const moon = document.getElementById('theme-icon-moon');
    const sun = document.getElementById('theme-icon-sun');

    if (btn) {
        const isDark = resolved === 'dark';
        btn.setAttribute('aria-pressed', isDark ? 'true' : 'false');
        btn.setAttribute('aria-label', isDark ? 'Ativar tema claro (caderno)' : 'Ativar tema escuro (leitura noturna)');
    }
    if (moon) moon.hidden = resolved === 'dark';
    if (sun) sun.hidden = resolved !== 'dark';
}

function setupThemeToggle() {
    const current = document.documentElement.getAttribute('data-theme') || 'light';
    applyTheme(current);

    document.getElementById('btn-theme-toggle')?.addEventListener('click', () => {
        const next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
        applyTheme(next);
        try {
            localStorage.setItem(THEME_STORAGE_KEY, next);
        } catch (_) {}
    });
}

// ── Botão de Cópia Acessível (Invoker Commands + Fallback) ───────────────────
const copyTimers = new WeakMap();
let lastCopyAnnouncement = '';

function legacyCopyText(text) {
    const previousFocus = document.activeElement;
    const field = Object.assign(document.createElement('textarea'), { value: text });
    field.setAttribute('readonly', '');
    field.style.cssText = 'position:fixed;inset-block-start:0;opacity:0';
    document.body.append(field);
    field.select();
    try {
        return document.execCommand('copy');
    } finally {
        field.remove();
        previousFocus?.focus({ preventScroll: true });
    }
}

function reportCopyResult(button, ok) {
    const tip = button.nextElementSibling;
    clearTimeout(copyTimers.get(button));
    button.removeAttribute('data-copied');
    button.removeAttribute('data-failed');

    let message = ok ? 'Copiado' : 'Não foi possível copiar';
    if (message === lastCopyAnnouncement) message += '\u00A0';
    lastCopyAnnouncement = message;

    if (tip) tip.textContent = '';
    void button.offsetWidth;
    button.setAttribute(ok ? 'data-copied' : 'data-failed', '');
    if (tip) {
        requestAnimationFrame(() => { tip.textContent = message; });
    }
    copyTimers.set(button, setTimeout(() => {
        button.removeAttribute('data-copied');
        button.removeAttribute('data-failed');
        if (tip) tip.textContent = '';
    }, 2000));
}

async function copyFromTarget(button, target) {
    if (!target) return;
    const text = target.matches('input, textarea')
        ? target.value.trim()
        : (target.textContent || '').trim();
    if (!text) return;
    try {
        await navigator.clipboard.writeText(text);
        reportCopyResult(button, true);
    } catch (_) {
        const ok = legacyCopyText(text);
        reportCopyResult(button, ok);
    }
}

function setupCopyCommands() {
    if ('CommandEvent' in window) {
        document.addEventListener('command', (event) => {
            if (event.command && event.command.startsWith('--copy')) {
                copyFromTarget(event.source, event.target);
            }
        }, true);
    } else {
        document.addEventListener('click', (event) => {
            if (event.defaultPrevented) return;
            const button = event.target.closest('button[command^="--copy"]');
            if (!button) return;
            const target = document.getElementById(button.getAttribute('commandfor'));
            if (target) copyFromTarget(button, target);
        });
    }
}

// ── Inicialização ────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', async () => {
    setupThemeToggle();
    setupCopyCommands();
    restoreFiltersFromUrl();
    setupModeSwitcher();
    setupFilters();
    setupPagination();
    setupNavigation();
    setupCategoriasToggle();
    setupDeleteDialog();
    setupSimuladoModule();
    setupKeyboardShortcuts();

    updateProgressLedger();
    setupSimMoreMenu();
    collapseCategoriasOnSmallScreens();

    await Promise.all([loadCategorias(), loadTopicos()]);
    populateFilterOptions(getFilterState().area);
    renderCategoriasChips();

    const params = new URLSearchParams(window.location.search);
    const urlSimSeed = normalizeSeedInput(params.get('simulado') || '');
    const urlSimNivel = (params.get('sim_nivel') || 'misto').trim().toLowerCase();

    if (urlSimSeed) {
        switchMainMode('simulado', { focusHeading: false });
        const nivelSelect = document.getElementById('simulado-nivel-select');
        if (nivelSelect && ['misto', 'todos', 'facil', 'medio', 'dificil'].includes(urlSimNivel)) {
            nivelSelect.value = urlSimNivel;
        }
        await startOrResumeSimuladoFromSeed(urlSimSeed, urlSimNivel);
        loadQuestionsPage(currentPage, { announce: false, syncUrl: false });
    } else {
        await loadQuestionsPage(currentPage, { announce: false });
    }
});

// ── Alternância Principal (Caderno <-> Simulado) ─────────────────────────────
function setupModeSwitcher() {
    document.getElementById('brand-home-link')?.addEventListener('click', (e) => {
        e.preventDefault();
        switchMainMode('banco');
    });
    document.getElementById('nav-btn-banco')?.addEventListener('click', () => {
        switchMainMode('banco');
    });
    document.getElementById('nav-btn-simulado')?.addEventListener('click', () => {
        switchMainMode('simulado');
    });
    document.getElementById('cta-open-simulado')?.addEventListener('click', () => {
        switchMainMode('simulado');
    });
}

function switchMainMode(mode, { focusHeading = true } = {}) {
    const homeView = document.getElementById('home-view');
    const detailView = document.getElementById('detail-view');
    const simView = document.getElementById('simulado-view');
    const navBanco = document.getElementById('nav-btn-banco');
    const navSim = document.getElementById('nav-btn-simulado');

    detailView.classList.remove('active');
    detailView.hidden = true;

    if (mode === 'simulado') {
        homeView.classList.remove('active');
        homeView.hidden = true;
        simView.hidden = false;
        simView.classList.add('active');
        navBanco?.removeAttribute('aria-current');
        navSim?.setAttribute('aria-current', 'page');

        const runnerOpen = !document.getElementById('simulado-runner-panel').hidden;
        document.title = simData && runnerOpen
            ? `${simuladoLabel(simState.seed, simState.nivel)} | OABQ`
            : `Simulado completo | OABQ`;

        if (runnerOpen && !simState.finished) {
            startSimuladoTimer();
        } else {
            refreshSavedDraftBanner();
            renderSimuladosList();
        }
        if (focusHeading) {
            document.getElementById('simulado-heading')?.focus();
        }
    } else {
        stopSimuladoTimer();
        simView.classList.remove('active');
        simView.hidden = true;
        homeView.hidden = false;
        homeView.classList.add('active');
        navSim?.removeAttribute('aria-current');
        navBanco?.setAttribute('aria-current', 'page');
        document.title = BASE_TITLE;
        syncUrlWithState();
        if (focusHeading) {
            document.getElementById('home-heading')?.focus();
        }
    }
}

// ── Atalhos de Teclado Não Intrusivos ────────────────────────────────────────
function setupKeyboardShortcuts() {
    document.addEventListener('keydown', (e) => {
        if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey || e.isComposing) return;
        if (document.querySelector('dialog[open]')) return;

        const tag = (e.target?.tagName || '').toLowerCase();
        if (tag === 'input' || tag === 'textarea' || tag === 'select' || e.target?.isContentEditable) {
            return;
        }

        const keyUpper = e.key.toUpperCase();
        const detailOpen = !document.getElementById('detail-view')?.hidden;
        const simRunnerOpen = !document.getElementById('simulado-view')?.hidden &&
            !document.getElementById('simulado-runner-panel')?.hidden;

        if (detailOpen) {
            if (e.key === 'Escape') {
                e.preventDefault();
                closeDetailView();
                return;
            }
            if (['A', 'B', 'C', 'D'].includes(keyUpper)) {
                const btn = document.querySelector(`#detail-content .js-alternativa[data-letra="${keyUpper}"]`);
                if (btn) {
                    e.preventDefault();
                    btn.click();
                }
                return;
            }
            if (e.key === 'ArrowLeft') {
                document.getElementById('btn-detail-prev')?.click();
            } else if (e.key === 'ArrowRight') {
                document.getElementById('btn-detail-next')?.click();
            }
            return;
        }

        if (simRunnerOpen) {
            if (['A', 'B', 'C', 'D'].includes(keyUpper) && !simState.finished) {
                const btn = document.querySelector(`#sim-question-container .js-sim-alt[data-letra="${keyUpper}"]`);
                if (btn) {
                    e.preventDefault();
                    btn.click();
                }
                return;
            }
            if (keyUpper === 'R' && !simState.finished) {
                const flagBtn = document.getElementById('btn-flag-question');
                if (flagBtn) {
                    e.preventDefault();
                    flagBtn.click();
                }
                return;
            }
            if (e.key === 'ArrowLeft') {
                document.getElementById('btn-sim-prev')?.click();
            } else if (e.key === 'ArrowRight') {
                document.getElementById('btn-sim-next')?.click();
            }
        }
    });
}

// ── Caderno de Questões: Filtros e URL ───────────────────────────────────────
function getFilterState() {
    return {
        q: (document.getElementById('search-input')?.value || '').trim(),
        area: document.getElementById('area-filter')?.value || '',
        topico: document.getElementById('topico-filter')?.value || '',
        nivel: (document.getElementById('nivel-filter')?.value || '').toLowerCase()
    };
}

function restoreFiltersFromUrl() {
    const params = new URLSearchParams(window.location.search);
    if (params.has('simulado')) return;
    const input = document.getElementById('search-input');
    const nivelSelect = document.getElementById('nivel-filter');

    if (input && params.get('q')) input.value = params.get('q');
    if (nivelSelect && params.get('nivel')) nivelSelect.value = params.get('nivel').toLowerCase();

    const p = parseInt(params.get('pagina'), 10);
    if (p && p > 0) currentPage = p;
}

function syncUrlWithState() {
    if (!document.getElementById('simulado-view')?.hidden) return;
    const { q, area, topico, nivel } = getFilterState();
    const params = new URLSearchParams();
    if (q) params.set('q', q);
    if (area) params.set('area', area);
    if (topico) params.set('topico', topico);
    if (nivel) params.set('nivel', nivel);
    if (currentPage > 1) params.set('pagina', String(currentPage));

    const qs = params.toString();
    const nextUrl = qs ? `${window.location.pathname}?${qs}` : window.location.pathname;
    window.history.replaceState(null, '', nextUrl);
}

// ── API: Categorias e Tópicos ────────────────────────────────────────────────
async function loadCategorias() {
    try {
        const res = await fetch('/api/categorias');
        if (!res.ok) return;
        allCategorias = await res.json();
    } catch (_) {
        allCategorias = [];
    }
}

async function loadTopicos() {
    try {
        const res = await fetch('/api/topicos');
        if (!res.ok) return;
        allTopicos = await res.json();
    } catch (_) {
        allTopicos = [];
    }
}

function populateFilterOptions(selectedArea = '') {
    const areaSelect = document.getElementById('area-filter');
    const topicoSelect = document.getElementById('topico-filter');
    if (!areaSelect || !topicoSelect) return;

    const urlParams = new URLSearchParams(window.location.search);
    const initialUrlArea = urlParams.has('simulado') ? '' : (urlParams.get('area') || '');
    const initialUrlTopico = urlParams.has('simulado') ? '' : (urlParams.get('topico') || '');

    if (areaSelect.options.length <= 1) {
        if (allCategorias.length > 0) {
            allCategorias.forEach(cat => {
                const opt = document.createElement('option');
                opt.value = cat.area;
                opt.textContent = `${cat.area} (${cat.total_questoes})`;
                areaSelect.appendChild(opt);
            });
        } else {
            const areasSet = new Set(allTopicos.map(t => t.area).filter(Boolean));
            Array.from(areasSet).sort((a, b) => a.localeCompare(b, 'pt-BR')).forEach(area => {
                const opt = document.createElement('option');
                opt.value = area;
                opt.textContent = area;
                areaSelect.appendChild(opt);
            });
        }

        if (!selectedArea && initialUrlArea) {
            areaSelect.value = initialUrlArea;
            selectedArea = areaSelect.value;
        }
    }

    const previousTopico = topicoSelect.value || initialUrlTopico;
    const filteredTopicos = selectedArea
        ? allTopicos.filter(t => t.area === selectedArea)
        : allTopicos;

    const defaultOpt = document.createElement('option');
    defaultOpt.value = '';
    defaultOpt.textContent = selectedArea
        ? `Todos os tópicos de ${selectedArea} (${filteredTopicos.length})`
        : `Todos os ${allTopicos.length || 88} tópicos`;
    topicoSelect.replaceChildren(defaultOpt);

    if (selectedArea) {
        filteredTopicos.forEach(t => {
            const opt = document.createElement('option');
            opt.value = String(t.id);
            opt.textContent = t.nome;
            topicoSelect.appendChild(opt);
        });
    } else {
        const byArea = new Map();
        filteredTopicos.forEach(t => {
            const key = t.area || 'Geral';
            if (!byArea.has(key)) byArea.set(key, []);
            byArea.get(key).push(t);
        });

        const orderedAreas = allCategorias.length > 0
            ? allCategorias.map(c => c.area).filter(a => byArea.has(a))
            : Array.from(byArea.keys());

        orderedAreas.forEach(areaName => {
            const group = document.createElement('optgroup');
            group.label = areaName;
            (byArea.get(areaName) || []).forEach(t => {
                const opt = document.createElement('option');
                opt.value = String(t.id);
                opt.textContent = t.nome;
                group.appendChild(opt);
            });
            topicoSelect.appendChild(group);
        });
    }

    if (previousTopico && Array.from(topicoSelect.querySelectorAll('option')).some(o => o.value === previousTopico)) {
        topicoSelect.value = previousTopico;
    }
}

function renderCategoriasChips() {
    const grid = document.getElementById('categorias-grid');
    if (!grid) return;

    const selectedArea = document.getElementById('area-filter')?.value || '';
    grid.replaceChildren();

    if (allCategorias.length === 0) return;

    const totalSum = totalGeralStats || allCategorias.reduce((acc, c) => acc + (c.total_questoes || 0), 0);

    const allChip = document.createElement('button');
    allChip.type = 'button';
    allChip.className = 'cat-chip';
    allChip.setAttribute('aria-pressed', selectedArea === '' ? 'true' : 'false');
    allChip.innerHTML = `<span>Todas as disciplinas</span><span class="cat-chip-count">${escapeHtml(formatNumber(totalSum))}</span>`;
    allChip.addEventListener('click', () => selectCategoryChip(''));
    grid.appendChild(allChip);

    allCategorias.forEach(cat => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'cat-chip';
        btn.setAttribute('aria-pressed', selectedArea === cat.area ? 'true' : 'false');
        btn.innerHTML = `
            <span>${escapeHtml(cat.area)}</span>
            <span class="cat-chip-count">${escapeHtml(formatNumber(cat.total_questoes))}</span>
        `;
        btn.addEventListener('click', () => selectCategoryChip(selectedArea === cat.area ? '' : cat.area));
        grid.appendChild(btn);
    });
}

function selectCategoryChip(areaValue) {
    const areaSelect = document.getElementById('area-filter');
    const topicoSelect = document.getElementById('topico-filter');
    if (areaSelect) areaSelect.value = areaValue;
    populateFilterOptions(areaValue);
    if (topicoSelect) topicoSelect.value = '';
    renderCategoriasChips();
    loadQuestionsPage(1, { announce: true });
}

function setupCategoriasToggle() {
    const btn = document.getElementById('btn-toggle-categorias');
    const grid = document.getElementById('categorias-grid');
    if (!btn || !grid) return;

    btn.addEventListener('click', () => {
        const isExpanded = btn.getAttribute('aria-expanded') === 'true';
        setCategoriasExpanded(!isExpanded);
    });
}

function setCategoriasExpanded(expanded) {
    const btn = document.getElementById('btn-toggle-categorias');
    const grid = document.getElementById('categorias-grid');
    if (!btn || !grid) return;
    btn.setAttribute('aria-expanded', expanded ? 'true' : 'false');
    grid.hidden = !expanded;
    btn.textContent = expanded ? 'Recolher disciplinas' : 'Mostrar disciplinas';
}

// No celular, as 20 disciplinas ocupam a tela inteira: começam recolhidas
function collapseCategoriasOnSmallScreens() {
    if (window.matchMedia && window.matchMedia('(max-width: 768px)').matches) {
        setCategoriasExpanded(false);
    }
}

// Menu "Opções" do simulado: fecha ao clicar fora, com Esc ou após uma ação
function setupSimMoreMenu() {
    const menu = document.getElementById('sim-more');
    if (!menu) return;
    document.addEventListener('click', (e) => {
        if (menu.open && !menu.contains(e.target)) menu.open = false;
    });
    menu.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && menu.open) {
            e.preventDefault();
            e.stopPropagation();
            menu.open = false;
            menu.querySelector('summary')?.focus();
        }
    });
    document.getElementById('btn-repeat-same-seed')?.addEventListener('click', () => {
        menu.open = false;
    });
}

// ── API: Paginação Server-Side de Questões ───────────────────────────────────
async function loadQuestionsPage(page = 1, { announce = false, syncUrl = true } = {}) {
    const container = document.getElementById('questoes-list-container');
    const summaryEl = document.getElementById('results-summary');
    const clearBtn = document.getElementById('btn-clear-filters');
    const { q, area, topico, nivel } = getFilterState();

    if (clearBtn) {
        clearBtn.hidden = !(q || area || topico || nivel);
    }

    if (activeAbortController) {
        activeAbortController.abort();
    }
    activeAbortController = new AbortController();

    const params = new URLSearchParams({
        pagina: String(page),
        por_pagina: String(PER_PAGE)
    });
    if (q) params.set('q', q);
    if (area) params.set('area', area);
    if (topico) params.set('topico', topico);
    if (nivel) params.set('nivel', nivel);

    try {
        const response = await fetch(`/api/questoes?${params.toString()}`, {
            signal: activeAbortController.signal
        });
        if (!response.ok) throw new Error(`Falha na consulta (HTTP ${response.status})`);
        const data = await response.json();

        pageQuestions = Array.isArray(data) ? data : (data.questoes || []);
        totalFiltered = Array.isArray(data) ? pageQuestions.length : (data.total ?? pageQuestions.length);
        totalPages = Array.isArray(data) ? Math.max(1, Math.ceil(totalFiltered / PER_PAGE)) : (data.pages || 1);
        currentPage = Array.isArray(data) ? page : (data.current_page || page);

        const stats = Array.isArray(data) ? null : data.stats;
        if (stats) {
            totalGeralStats = stats.total ?? totalGeralStats;
            document.getElementById('stat-total').textContent = formatNumber(stats.total);
            document.getElementById('stat-faceis').textContent = formatNumber(stats.faceis);
            document.getElementById('stat-medias').textContent = formatNumber(stats.medias);
            document.getElementById('stat-dificeis').textContent = formatNumber(stats.dificeis);
            const statTopicosEl = document.getElementById('stat-topicos');
            if (statTopicosEl) {
                statTopicosEl.textContent = formatNumber(stats.topicos ?? (allTopicos.length || 88));
            }
        }

        if (syncUrl) syncUrlWithState();
        renderQuestionsList();
        updatePagination();

        const hasActiveFilter = Boolean(q || area || topico || nivel);
        const summaryMsg = hasActiveFilter
            ? `Mostrando ${formatNumber(pageQuestions.length)} de ${formatNumber(totalFiltered)} questões encontradas (acervo total: ${formatNumber(totalGeralStats || totalFiltered)})`
            : `Página ${currentPage} de ${totalPages} — ${formatNumber(totalFiltered)} questões disponíveis`;

        if (summaryEl) summaryEl.textContent = summaryMsg;

        if (announce) {
            const live = document.getElementById('live-status');
            if (live) {
                live.textContent = `${totalFiltered} ${totalFiltered === 1 ? 'questão encontrada' : 'questões encontradas'}. Página ${currentPage} de ${totalPages}.`;
            }
        }
    } catch (err) {
        if (err.name === 'AbortError') return;
        if (summaryEl) summaryEl.textContent = 'Não foi possível carregar o acervo.';
        container.innerHTML = `
            <div class="empty-state" role="alert">
                <div style="color:var(--red);margin-bottom:0.5rem;">${svgIcon('alert')}</div>
                <h3>Conexão indisponível com o banco de questões</h3>
                <p>${escapeHtml(err.message)}. Verifique se o servidor local está em execução e tente novamente.</p>
                <div style="margin-top:1.1rem;">
                    <button type="button" id="btn-retry-load" class="btn btn-primary">Tentar novamente</button>
                </div>
            </div>`;
        container.querySelector('#btn-retry-load')?.addEventListener('click', () => {
            loadQuestionsPage(currentPage, { announce: true });
        });
    }
}

function renderQuestionsList() {
    const container = document.getElementById('questoes-list-container');
    container.replaceChildren();

    if (pageQuestions.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <div style="color:var(--text-muted);margin-bottom:0.5rem;">${svgIcon('search')}</div>
                <h3>Nenhuma questão corresponde aos filtros selecionados</h3>
                <p>Remova um dos filtros ativos ou busque por outro instituto jurídico, artigo ou súmula.</p>
                <div style="margin-top:1.1rem;">
                    <button type="button" id="btn-empty-clear" class="btn btn-ghost">Limpar todos os filtros</button>
                </div>
            </div>`;
        container.querySelector('#btn-empty-clear')?.addEventListener('click', () => {
            document.getElementById('btn-clear-filters')?.click();
        });
        return;
    }

    const fragment = document.createDocumentFragment();
    const progress = readProgress();
    pageQuestions.forEach((q, idx) => {
        const card = document.createElement('article');
        card.className = 'questao-card';

        const topicosTxt = (q.topicos || [])
            .map(t => (typeof t === 'string' ? t : t.nome))
            .filter(Boolean)
            .join(' · ');
        const enunciadoStr = (q.enunciado || '').replace(/\s+/g, ' ').trim();
        const preview = enunciadoStr.length > 260
            ? enunciadoStr.substring(0, 260).replace(/\s+\S*$/, '') + '…'
            : enunciadoStr;
        const nivelKey = (q.nivel || '').toLowerCase();
        const jaRespondida = Boolean(progress[String(q.id)]);
        if (jaRespondida) card.classList.add('is-done');

        // Somente conteúdo de fraseado (span) dentro do <button>, para HTML válido
        card.innerHTML = `
            <button type="button" class="questao-card-link" data-questao-id="${escapeHtml(q.id)}">
                <span class="questao-card-main">
                    <span class="questao-meta">
                        <span class="badge badge-area">${escapeHtml(q.area || 'OAB / FGV')}</span>
                        <span class="badge badge-${escapeHtml(nivelKey)}">${escapeHtml(formatNivel(q.nivel))}</span>
                        ${progressChipHtml(q.id)}
                    </span>
                    ${q.vinheta ? `<span class="questao-titulo">${escapeHtml(q.vinheta)}</span>` : ''}
                    <span class="questao-enunciado">${escapeHtml(preview)}</span>
                    <span class="questao-footer">
                        ${topicosTxt ? `<span class="questao-topico">${escapeHtml(topicosTxt)}</span>` : ''}
                        <span class="questao-id">Nº ${escapeHtml(q.id)}</span>
                    </span>
                </span>
                <span class="questao-card-cta">
                    <span>${jaRespondida ? 'Refazer' : 'Resolver'}</span>
                    ${svgIcon('arrow-right', 'icon-svg-sm')}
                </span>
            </button>
        `;
        const triggerBtn = card.querySelector('.questao-card-link');
        triggerBtn.addEventListener('click', () => openQuestion(q, triggerBtn, idx));
        fragment.appendChild(card);
    });
    container.replaceChildren(fragment);
}

function setupFilters() {
    const form = document.getElementById('filter-form');
    const input = document.getElementById('search-input');
    const areaSelect = document.getElementById('area-filter');
    const topicoSelect = document.getElementById('topico-filter');
    const nivelSelect = document.getElementById('nivel-filter');
    const clearBtn = document.getElementById('btn-clear-filters');

    form?.addEventListener('submit', (e) => {
        e.preventDefault();
        clearTimeout(searchTimeout);
        loadQuestionsPage(1, { announce: true });
    });
    input?.addEventListener('input', () => {
        clearTimeout(searchTimeout);
        searchTimeout = setTimeout(() => loadQuestionsPage(1, { announce: true }), 320);
    });
    areaSelect?.addEventListener('change', () => {
        populateFilterOptions(areaSelect.value);
        if (topicoSelect) topicoSelect.value = '';
        renderCategoriasChips();
        loadQuestionsPage(1, { announce: true });
    });
    topicoSelect?.addEventListener('change', () => loadQuestionsPage(1, { announce: true }));
    nivelSelect?.addEventListener('change', () => loadQuestionsPage(1, { announce: true }));
    clearBtn?.addEventListener('click', () => {
        if (input) input.value = '';
        if (areaSelect) areaSelect.value = '';
        populateFilterOptions('');
        if (topicoSelect) topicoSelect.value = '';
        if (nivelSelect) nivelSelect.value = '';
        renderCategoriasChips();
        loadQuestionsPage(1, { announce: true });
    });
}

function setupPagination() {
    const go = (targetPage) => {
        if (targetPage >= 1 && targetPage <= totalPages && targetPage !== currentPage) {
            loadQuestionsPage(targetPage, { announce: true });
            document.getElementById('home-heading')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
    };

    document.getElementById('btn-first')?.addEventListener('click', () => go(1));
    document.getElementById('btn-prev')?.addEventListener('click', () => go(currentPage - 1));
    document.getElementById('btn-next')?.addEventListener('click', () => go(currentPage + 1));
    document.getElementById('btn-last')?.addEventListener('click', () => go(totalPages));
}

function updatePagination() {
    const pagination = document.getElementById('pagination');
    if (!pagination) return;

    pagination.hidden = totalPages <= 1;
    document.getElementById('page-info').textContent =
        `Página ${currentPage} de ${totalPages}`;

    const atStart = currentPage <= 1;
    const atEnd = currentPage >= totalPages;
    document.getElementById('btn-first').disabled = atStart;
    document.getElementById('btn-prev').disabled = atStart;
    document.getElementById('btn-next').disabled = atEnd;
    document.getElementById('btn-last').disabled = atEnd;
}

// ── Visão de Questão Individual ──────────────────────────────────────────────
function closeDetailView() {
    const detailView = document.getElementById('detail-view');
    const homeView = document.getElementById('home-view');
    const errEl = document.getElementById('detail-error');

    if (errEl) errEl.hidden = true;
    detailView.classList.remove('active');
    detailView.hidden = true;
    homeView.hidden = false;
    homeView.classList.add('active');
    document.title = BASE_TITLE;

    // Re-renderiza para exibir o selo "Você acertou/errou" recém-gravado
    const lastId = lastTriggerButton?.getAttribute?.('data-questao-id');
    renderQuestionsList();
    const freshTrigger = lastId
        ? document.querySelector(`#questoes-list-container .questao-card-link[data-questao-id="${CSS.escape(lastId)}"]`)
        : null;

    if (freshTrigger) {
        lastTriggerButton = freshTrigger;
        freshTrigger.focus();
    } else {
        document.getElementById('home-heading')?.focus();
    }
}

function setupNavigation() {
    document.getElementById('btn-voltar')?.addEventListener('click', (e) => {
        e.preventDefault();
        closeDetailView();
    });

    document.getElementById('btn-detail-prev')?.addEventListener('click', () => goToSiblingQuestion(-1));
    document.getElementById('btn-detail-next')?.addEventListener('click', () => goToSiblingQuestion(1));
}

// Navega para a questão vizinha, carregando a página anterior/seguinte quando necessário
let siblingNavBusy = false;
async function goToSiblingQuestion(step) {
    if (siblingNavBusy || currentDetailIndex < 0) return;
    const target = currentDetailIndex + step;

    if (target >= 0 && target < pageQuestions.length) {
        openQuestion(pageQuestions[target], null, target);
        return;
    }

    const targetPage = currentPage + step;
    if (targetPage < 1 || targetPage > totalPages) return;

    siblingNavBusy = true;
    try {
        await loadQuestionsPage(targetPage, { announce: false });
        if (currentPage !== targetPage || pageQuestions.length === 0) return;
        const idx = step > 0 ? 0 : pageQuestions.length - 1;
        openQuestion(pageQuestions[idx], null, idx);
    } finally {
        siblingNavBusy = false;
    }
}

function updateDetailNavButtons() {
    const btnPrev = document.getElementById('btn-detail-prev');
    const btnNext = document.getElementById('btn-detail-next');
    const isFirst = currentDetailIndex <= 0 && currentPage <= 1;
    const isLast = currentDetailIndex >= pageQuestions.length - 1 && currentPage >= totalPages;
    if (btnPrev) btnPrev.disabled = currentDetailIndex < 0 || isFirst;
    if (btnNext) btnNext.disabled = currentDetailIndex < 0 || isLast;
    return { isLast };
}

function filterByAreaAndOptionalTopico(areaName, topicoId = '') {
    closeDetailView();
    const areaSelect = document.getElementById('area-filter');
    const topicoSelect = document.getElementById('topico-filter');
    if (areaSelect) areaSelect.value = areaName || '';
    populateFilterOptions(areaName || '');
    if (topicoSelect) topicoSelect.value = topicoId ? String(topicoId) : '';
    renderCategoriasChips();
    loadQuestionsPage(1, { announce: true });
}

window.openQuestion = function(q, triggerEl = null, indexInPage = -1) {
    currentDetailIndex = indexInPage >= 0
        ? indexInPage
        : pageQuestions.findIndex(item => item.id === q.id);

    // Ao voltar, o foco retorna ao card da questão que estava aberta
    lastTriggerButton = document.querySelector(
        `#questoes-list-container .questao-card-link[data-questao-id="${CSS.escape(String(q.id))}"]`
    ) || triggerEl || lastTriggerButton;

    const { isLast } = updateDetailNavButtons();

    const homeView = document.getElementById('home-view');
    const detailView = document.getElementById('detail-view');
    const errEl = document.getElementById('detail-error');
    if (errEl) errEl.hidden = true;

    homeView.classList.remove('active');
    homeView.hidden = true;
    detailView.hidden = false;
    detailView.classList.add('active');

    const titleText = q.area || 'Questão OAB';
    const detailTitle = document.getElementById('detail-title');
    detailTitle.textContent = titleText;
    const positionEl = document.getElementById('detail-position');
    if (positionEl) {
        const absPos = currentDetailIndex >= 0 ? (currentPage - 1) * PER_PAGE + currentDetailIndex + 1 : null;
        positionEl.textContent = absPos
            ? `Questão ${formatNumber(absPos)} de ${formatNumber(totalFiltered)}`
            : 'Questão';
    }
    document.title = `${titleText} — Questão ${q.id} | OABQ`;

    const detailContainer = document.getElementById('detail-content');
    const topicosHtml = (q.topicos || []).map(t => {
        const tNome = typeof t === 'string' ? t : t.nome;
        const tId = typeof t === 'object' && t.id ? t.id : '';
        return `<button type="button" class="badge badge-topico badge-clickable js-filter-topico" data-area="${escapeHtml(q.area || '')}" data-topico-id="${escapeHtml(tId)}">${escapeHtml(tNome)}</button>`;
    }).join('');
    const nivelKey = (q.nivel || '').toLowerCase();

    let html = `
        <div class="meta-badges">
            <button type="button" class="badge badge-area badge-clickable js-filter-area" data-area="${escapeHtml(q.area || '')}">${escapeHtml(q.area || 'OAB / FGV')}</button>
            <span class="badge badge-${escapeHtml(nivelKey)}">${escapeHtml(formatNivel(q.nivel))}</span>
            ${q.ano ? `<span class="badge badge-ano">${escapeHtml(q.ano)}</span>` : ''}
            ${topicosHtml}
        </div>`;

    if (q.vinheta) {
        html += `
        <div class="vinheta-box">
            <div class="vinheta-label">Tema</div>
            <div>${escapeHtml(q.vinheta)}</div>
        </div>`;
    }

    html += `
        <div class="enunciado-box">${renderParagraphs(q.enunciado)}</div>
        <div class="alternativas">
            <h3>Qual alternativa está correta?</h3>
            <div class="alternativas-list">`;

    const orderedAlts = (q.alternativas || []).toSorted((a, b) =>
        String(a.letra || '').localeCompare(String(b.letra || ''))
    );

    orderedAlts.forEach(alt => {
        const correta = Boolean(alt.is_correta ?? alt.correta);
        html += `
            <button type="button" class="alternativa js-alternativa" data-letra="${escapeHtml(alt.letra)}" aria-pressed="false" data-correta="${correta ? 'true' : 'false'}">
                <span class="alt-letra">${escapeHtml(alt.letra)}</span>
                <span class="alt-texto">${escapeHtml(alt.texto)}</span>
                <span class="alt-badge-correta" hidden>Correta</span>
                <span class="alt-badge-errada" hidden>Incorreta</span>
            </button>`;
    });

    html += `</div></div>
        <div class="answer-feedback js-answer-feedback" hidden></div>`;

    if (q.comentario) {
        html += `
        <div class="comentario-box blur-box js-comentario">
            <div class="comentario-label">Gabarito comentado</div>
            <div class="blur-overlay js-blur-msg">Responda para ver o comentário e a base legal</div>
            <div class="js-comentario-texto" style="filter:blur(5px);user-select:none;">
                ${renderParagraphs(q.comentario)}
            </div>
        </div>`;
    }

    if (Array.isArray(q.referencias) && q.referencias.length > 0) {
        const refsItems = q.referencias.map(r => `
            <li>
                ${r.titulo ? `<strong>${escapeHtml(r.titulo)}</strong>` : ''}
                ${r.autores ? ` — ${escapeHtml(r.autores)}` : ''}
                ${r.pagina ? `, p. ${escapeHtml(r.pagina)}` : ''}
            </li>`).join('');
        html += `
        <div class="referencias-box">
            <h4>Dispositivos legais e precedentes citados</h4>
            <ul>${refsItems}</ul>
        </div>`;
    }

    html += `
        <div class="detail-next-row js-next-row" hidden>
            ${isLast
                ? `<button type="button" class="btn btn-ghost btn-lg js-back-to-list">${svgIcon('arrow-left', 'icon-svg-sm')}<span>Voltar para a lista</span></button>`
                : `<button type="button" class="btn btn-primary btn-lg js-next-question"><span>Próxima questão</span>${svgIcon('arrow-right', 'icon-svg-sm')}</button>`}
        </div>
        <div class="card-footer-info">
            <span>${q.fonte ? `Fonte: ${escapeHtml(q.fonte)}` : ''} · Nº ${escapeHtml(q.id)}</span>
            <details class="admin-tools">
                <summary>Gerenciar questão</summary>
                <button type="button" class="btn btn-danger btn-sm js-delete-btn">Excluir do acervo</button>
            </details>
        </div>`;

    detailContainer.innerHTML = html;

    detailContainer.querySelector('.js-filter-area')?.addEventListener('click', (e) => {
        filterByAreaAndOptionalTopico(e.currentTarget.getAttribute('data-area') || '');
    });
    detailContainer.querySelectorAll('.js-filter-topico').forEach(btn => {
        btn.addEventListener('click', () => {
            filterByAreaAndOptionalTopico(
                btn.getAttribute('data-area') || '',
                btn.getAttribute('data-topico-id') || ''
            );
        });
    });

    detailContainer.querySelector('.js-delete-btn')?.addEventListener('click', () => promptDeleteQuestion(q.id));
    detailContainer.querySelector('.js-next-question')?.addEventListener('click', () => goToSiblingQuestion(1));
    detailContainer.querySelector('.js-back-to-list')?.addEventListener('click', () => closeDetailView());

    const alternativas = detailContainer.querySelectorAll('.js-alternativa');
    let respondida = false;

    alternativas.forEach(alt => {
        alt.addEventListener('click', function() {
            if (respondida) return;
            respondida = true;
            this.setAttribute('aria-pressed', 'true');
            detailContainer.classList.add('is-answered');

            const letraMarcada = this.getAttribute('data-letra');
            const correctBtn = Array.from(alternativas).find(a => a.getAttribute('data-correta') === 'true');
            const letraCorreta = correctBtn?.getAttribute('data-letra') || '?';

            const isCorreta = this.getAttribute('data-correta') === 'true';
            if (isCorreta) {
                this.classList.add('alternativa-correta');
                this.querySelector('.alt-badge-correta').hidden = false;
            } else {
                this.classList.add('alternativa-errada');
                this.querySelector('.alt-badge-errada').hidden = false;
                if (correctBtn) {
                    correctBtn.classList.add('alternativa-correta');
                    correctBtn.querySelector('.alt-badge-correta').hidden = false;
                }
            }

            recordProgress(q.id, letraMarcada, isCorreta);

            const feedback = detailContainer.querySelector('.js-answer-feedback');
            if (feedback) {
                feedback.classList.add(isCorreta ? 'is-correct' : 'is-wrong');
                feedback.innerHTML = isCorreta
                    ? `${svgIcon('check-circle')}<div><strong>Você acertou!</strong><span>A resposta é a letra ${escapeHtml(letraCorreta)}. Confira o comentário abaixo para fixar o fundamento.</span></div>`
                    : `${svgIcon('x-circle')}<div><strong>Não foi dessa vez.</strong><span>Você marcou a letra ${escapeHtml(letraMarcada)}; a correta é a letra ${escapeHtml(letraCorreta)}. Leia o comentário para entender o porquê.</span></div>`;
                feedback.hidden = false;
                const live = document.getElementById('live-status');
                if (live) {
                    live.textContent = isCorreta
                        ? `Você acertou. Resposta correta: letra ${letraCorreta}.`
                        : `Resposta incorreta. Você marcou ${letraMarcada}; a correta é ${letraCorreta}.`;
                }
                feedback.scrollIntoView({
                    behavior: prefersReducedMotion() ? 'auto' : 'smooth',
                    block: 'nearest'
                });
            }

            const nextRow = detailContainer.querySelector('.js-next-row');
            if (nextRow) nextRow.hidden = false;

            const comentarioBox = detailContainer.querySelector('.js-comentario');
            if (comentarioBox) {
                comentarioBox.classList.remove('blur-box');
                const overlay = comentarioBox.querySelector('.js-blur-msg');
                if (overlay) overlay.hidden = true;
                const pText = comentarioBox.querySelector('.js-comentario-texto');
                if (pText) {
                    pText.style.filter = 'none';
                    pText.style.userSelect = 'auto';
                }
            }
        });
    });

    detailTitle.focus();
    window.scrollTo({ top: 0, behavior: 'instant' });
};

function setupDeleteDialog() {
    const dialog = document.getElementById('delete-dialog');
    const cancelBtn = document.getElementById('btn-cancel-delete');
    const confirmBtn = document.getElementById('btn-confirm-delete');
    if (!dialog) return;

    cancelBtn?.addEventListener('click', () => {
        pendingDeleteId = null;
        dialog.close();
    });

    confirmBtn?.addEventListener('click', async () => {
        if (!pendingDeleteId) return;
        confirmBtn.disabled = true;
        try {
            await executeDeleteQuestion(pendingDeleteId);
            dialog.close();
        } finally {
            confirmBtn.disabled = false;
            pendingDeleteId = null;
        }
    });
}

function promptDeleteQuestion(id) {
    const dialog = document.getElementById('delete-dialog');
    pendingDeleteId = id;
    if (dialog && typeof dialog.showModal === 'function') {
        dialog.showModal();
    }
}

async function executeDeleteQuestion(id) {
    const errEl = document.getElementById('detail-error');
    try {
        const res = await fetch(`/api/questoes/${id}`, { method: 'DELETE' });
        if (res.ok) {
            lastTriggerButton = null;
            await loadCategorias();
            renderCategoriasChips();
            closeDetailView();
            await loadQuestionsPage(currentPage, { announce: true });
        } else if (errEl) {
            errEl.textContent = 'Não foi possível excluir a questão no momento.';
            errEl.hidden = false;
        }
    } catch (_) {
        if (errEl) {
            errEl.textContent = 'Falha de conexão com o servidor ao tentar excluir a questão.';
            errEl.hidden = false;
        }
    }
}

// ═════════════════════════════════════════════════════════════════════════════
// ── SIMULADO DE 80 QUESTÕES BASEADO EM SEEDS ─────────────────────────────────
// ═════════════════════════════════════════════════════════════════════════════

// O código (seed) do simulado é gerado e guardado por baixo dos panos;
// o estudante só vê "Simulado 1, 2, 3..." na lista.
function generateUniqueSeed(nivel) {
    let seed = generateClientSeed();
    for (let i = 0; i < 5 && findSimulado(seed, nivel); i++) {
        seed = generateClientSeed();
    }
    return seed;
}

function setupSimuladoModule() {
    const form = document.getElementById('simulado-form');

    form?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const nivel = document.getElementById('simulado-nivel-select')?.value || 'misto';
        const modo = document.querySelector('input[name="modo"]:checked')?.value || 'prova';
        await launchSimulado({ seed: generateUniqueSeed(nivel), nivel, modo, resetAttempt: true });
    });

    document.getElementById('btn-resume-simulado')?.addEventListener('click', async () => {
        const entry = latestInProgressSimulado();
        if (entry) await resumeSimulado(entry);
    });

    document.getElementById('btn-discard-saved')?.addEventListener('click', () => {
        const entry = latestInProgressSimulado();
        if (entry) confirmRemoveSimulado(entry);
    });

    document.getElementById('btn-toggle-all-simulados')?.addEventListener('click', () => {
        simListExpanded = !simListExpanded;
        renderSimuladosList();
    });

    document.getElementById('btn-back-sim-setup')?.addEventListener('click', () => {
        stopSimuladoTimer();
        persistDraft();
        document.getElementById('simulado-runner-panel').hidden = true;
        document.getElementById('simulado-setup-panel').hidden = false;
        window.history.replaceState(null, '', window.location.pathname);
        document.title = 'Simulado completo | OABQ';
        refreshSavedDraftBanner();
        renderSimuladosList();
        document.getElementById('simulado-heading')?.focus();
    });

    document.getElementById('btn-pause-timer')?.addEventListener('click', () => {
        if (simState.finished) return;
        simState.timerPaused = !simState.timerPaused;
        const pauseBtn = document.getElementById('btn-pause-timer');
        if (pauseBtn) {
            pauseBtn.setAttribute('aria-pressed', simState.timerPaused ? 'true' : 'false');
            setPauseLabel(simState.timerPaused);
        }
        persistDraft();
    });

    document.getElementById('btn-repeat-same-seed')?.addEventListener('click', () => {
        if (!simData) return;
        openSimConfirmDialog({
            title: 'Recomeçar este simulado do zero?',
            description: 'Suas respostas desta tentativa serão apagadas. As mesmas 80 questões continuam, e o tempo volta para 5 horas.',
            confirmLabel: 'Recomeçar',
            onConfirm: () => {
                resetSimStateForCurrentBooklet();
                renderSimuladoRunner();
                startSimuladoTimer();
            }
        });
    });

    document.getElementById('btn-finish-simulado')?.addEventListener('click', () => {
        if (!simData || simState.finished) return;
        const answeredCount = Object.keys(simState.answers).length;
        const missing = simData.total - answeredCount;
        const desc = missing > 0
            ? `Você respondeu ${answeredCount} de ${simData.total} questões. As ${missing} em branco contam como erro. Quer entregar mesmo assim?`
            : `Você respondeu todas as ${simData.total} questões. Quer entregar e ver sua nota?`;

        openSimConfirmDialog({
            title: 'Entregar o simulado?',
            description: desc,
            confirmLabel: 'Entregar e ver nota',
            onConfirm: () => finalizeSimulado()
        });
    });

    // Filtro de destaque na Folha de Respostas
    document.querySelectorAll('#sim-map-filters .map-filter-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            simMapFilter = btn.getAttribute('data-map-filter') || 'all';
            document.querySelectorAll('#sim-map-filters .map-filter-btn').forEach(b => {
                b.setAttribute('aria-pressed', b === btn ? 'true' : 'false');
            });
            renderSimAnswerMap();
        });
    });

    // Pular direto para a próxima questão em branco
    document.getElementById('btn-next-unanswered')?.addEventListener('click', () => {
        if (!simData) return;
        const total = simData.questoes.length;
        for (let offset = 1; offset <= total; offset++) {
            const idx = (simState.currentIndex + offset) % total;
            const q = simData.questoes[idx];
            if (!simState.answers[q.numero_caderno]) {
                simState.currentIndex = idx;
                persistDraft();
                renderSimuladoRunner();
                return;
            }
        }
    });

    setupSimConfirmDialog();
    refreshSavedDraftBanner();
    renderSimuladosList();
}

function setPauseLabel(paused) {
    const label = document.querySelector('#btn-pause-timer .js-pause-label');
    if (label) label.textContent = paused ? 'Retomar' : 'Pausar';
}

function setupSimConfirmDialog() {
    const dialog = document.getElementById('simulado-confirm-dialog');
    const cancelBtn = document.getElementById('btn-sim-dialog-cancel');
    const confirmBtn = document.getElementById('btn-sim-dialog-confirm');
    if (!dialog) return;

    cancelBtn?.addEventListener('click', () => {
        pendingSimDialogAction = null;
        dialog.close();
    });
    confirmBtn?.addEventListener('click', () => {
        const fn = pendingSimDialogAction;
        pendingSimDialogAction = null;
        dialog.close();
        if (typeof fn === 'function') fn();
    });
}

function openSimConfirmDialog({ title, description, confirmLabel, onConfirm }) {
    const dialog = document.getElementById('simulado-confirm-dialog');
    document.getElementById('sim-dialog-title').textContent = title;
    document.getElementById('sim-dialog-desc').textContent = description;
    document.getElementById('btn-sim-dialog-confirm').textContent = confirmLabel;
    pendingSimDialogAction = onConfirm;
    if (dialog && typeof dialog.showModal === 'function') {
        dialog.showModal();
    } else if (typeof onConfirm === 'function') {
        onConfirm();
    }
}

// ── Simulados Gerados: registro em cookie + rascunhos por simulado ───────────
// O cookie guarda só o índice compacto (cabe nos ~4 KB de um cookie).
// As respostas de cada tentativa ficam no localStorage, uma entrada por simulado.
const SIMULADOS_COOKIE = 'oabq_simulados';
const SIMULADOS_COOKIE_VERSION = '1';
const SIMULADOS_MAX = 20;
const SIMULADOS_COOKIE_MAX_CHARS = 3800;
const SIMULADOS_VISIBLE = 5;
let simListExpanded = false;

const NIVEL_TO_CODE = { misto: 'x', todos: 't', facil: 'f', medio: 'm', dificil: 'd' };
const CODE_TO_NIVEL = Object.fromEntries(Object.entries(NIVEL_TO_CODE).map(([k, v]) => [v, k]));

function readCookie(name) {
    const prefix = `${name}=`;
    const found = document.cookie.split('; ').find(part => part.startsWith(prefix));
    return found ? found.slice(prefix.length) : null;
}

function writeCookie(name, value, maxAgeDays = 365) {
    const secure = window.location.protocol === 'https:' ? '; Secure' : '';
    document.cookie = `${name}=${value}; Max-Age=${maxAgeDays * 86400}; Path=/; SameSite=Lax${secure}`;
}

function simKey(seed, nivel) {
    return `${seed}::${nivel || 'misto'}`;
}

function formatNivelCurto(nivel) {
    const map = {
        misto: 'Igual à prova da FGV',
        todos: 'Todos os níveis',
        facil: 'Só fáceis',
        medio: 'Só médias',
        dificil: 'Só difíceis'
    };
    return map[String(nivel || '').toLowerCase()] || formatNivel(nivel);
}

// Formato: "1~N|campo:campo:...|campo:..." (N = próximo número de simulado, nunca reaproveitado).
// Cada campo passa por encodeURIComponent, então ":" e "|" nunca aparecem dentro de um valor.
function serializeSimulados(list, nextId) {
    const rows = list.map(e => [
        e.id,
        e.seed,
        NIVEL_TO_CODE[e.nivel] || 'x',
        e.modo === 'treino' ? 'e' : 'p',
        Math.floor(e.criadoEm / 1000).toString(36),
        Math.floor(e.atualizadoEm / 1000).toString(36),
        e.status === 'concluido' ? 'c' : 'a',
        e.respondidas,
        e.acertos,
        e.total
    ].map(v => encodeURIComponent(String(v))).join(':'));
    return [`${SIMULADOS_COOKIE_VERSION}~${nextId}`, ...rows].join('|');
}

function maxSimuladoId(list) {
    return list.reduce((max, e) => Math.max(max, e.id || 0), 0);
}

function parseSimulados(raw) {
    const [header, ...rows] = String(raw || '').split('|');
    const [version, counter] = header.split('~');
    if (version !== SIMULADOS_COOKIE_VERSION) return { list: [], nextId: 1 };
    const list = [];
    for (const row of rows) {
        try {
            const f = row.split(':').map(decodeURIComponent);
            if (f.length < 10 || !f[1]) continue;
            list.push({
                id: Number(f[0]) || 0,
                seed: f[1],
                nivel: CODE_TO_NIVEL[f[2]] || 'misto',
                modo: f[3] === 'e' ? 'treino' : 'prova',
                criadoEm: parseInt(f[4], 36) * 1000 || Date.now(),
                atualizadoEm: parseInt(f[5], 36) * 1000 || Date.now(),
                status: f[6] === 'c' ? 'concluido' : 'andamento',
                respondidas: Number(f[7]) || 0,
                acertos: Number.isFinite(Number(f[8])) ? Number(f[8]) : -1,
                total: Number(f[9]) || 80
            });
        } catch (_) { /* linha corrompida: ignora */ }
    }
    const nextId = Math.max(parseInt(counter, 10) || 1, maxSimuladoId(list) + 1);
    return { list, nextId };
}

function readSimuladosState() {
    const raw = readCookie(SIMULADOS_COOKIE);
    if (raw === null) {
        const list = migrateLegacySimulados();
        return { list, nextId: maxSimuladoId(list) + 1 };
    }
    return parseSimulados(raw);
}

function readSimulados() {
    return readSimuladosState().list;
}

function writeSimulados(list, nextId = readSimuladosState().nextId) {
    const counter = Math.max(nextId || 1, maxSimuladoId(list) + 1);
    let sorted = list
        .toSorted((a, b) => b.atualizadoEm - a.atualizadoEm)
        .slice(0, SIMULADOS_MAX);
    let value = serializeSimulados(sorted, counter);
    while (value.length > SIMULADOS_COOKIE_MAX_CHARS && sorted.length > 0) {
        sorted = sorted.slice(0, -1);
        value = serializeSimulados(sorted, counter);
    }
    writeCookie(SIMULADOS_COOKIE, value);

    // Rascunhos de simulados que saíram da lista não servem mais
    const keep = new Set(sorted.map(e => simKey(e.seed, e.nivel)));
    const drafts = readDrafts();
    let changed = false;
    for (const key of Object.keys(drafts)) {
        if (!keep.has(key)) {
            delete drafts[key];
            changed = true;
        }
    }
    if (changed) writeDrafts(drafts);
    return sorted;
}

function findSimulado(seed, nivel) {
    const key = simKey(seed, nivel);
    return readSimulados().find(e => simKey(e.seed, e.nivel) === key) || null;
}

function upsertSimulado(patch) {
    const { list, nextId: storedNext } = readSimuladosState();
    let nextId = storedNext;
    const key = simKey(patch.seed, patch.nivel);
    const now = Date.now();
    const existing = list.find(e => simKey(e.seed, e.nivel) === key);
    if (existing) {
        Object.assign(existing, patch, { atualizadoEm: now });
    } else {
        const newId = nextId;
        nextId += 1;
        list.push({
            id: newId,
            seed: patch.seed,
            nivel: patch.nivel || 'misto',
            modo: patch.modo || 'prova',
            criadoEm: now,
            atualizadoEm: now,
            status: 'andamento',
            respondidas: 0,
            acertos: -1,
            total: 80,
            ...patch
        });
    }
    writeSimulados(list, nextId);
    return findSimulado(patch.seed, patch.nivel);
}

function removeSimulado(seed, nivel) {
    const key = simKey(seed, nivel);
    writeSimulados(readSimulados().filter(e => simKey(e.seed, e.nivel) !== key));
    clearDraftFor(seed, nivel);
}

function simuladoLabel(seed, nivel) {
    const entry = findSimulado(seed, nivel);
    return entry ? `Simulado ${entry.id}` : 'Simulado';
}

// Converte o histórico/rascunho antigos (só localStorage) para o novo registro
function migrateLegacySimulados() {
    const list = [];
    try {
        const history = JSON.parse(localStorage.getItem(HISTORY_STORAGE_KEY) || '[]');
        if (Array.isArray(history)) {
            history.toReversed().forEach(item => {
                if (!item || !item.seed) return;
                const key = simKey(item.seed, item.nivel);
                if (list.some(e => simKey(e.seed, e.nivel) === key)) return;
                const ts = item.finishedAt ? Date.parse(item.finishedAt) || Date.now() : Date.now();
                list.push({
                    id: list.length + 1,
                    seed: item.seed,
                    nivel: item.nivel || 'misto',
                    modo: 'prova',
                    criadoEm: ts,
                    atualizadoEm: ts,
                    status: 'concluido',
                    respondidas: item.total || 80,
                    acertos: Number(item.acertos) || 0,
                    total: item.total || 80
                });
            });
        }
        const legacyDraft = JSON.parse(localStorage.getItem(DRAFT_STORAGE_KEY) || 'null');
        if (legacyDraft && legacyDraft.seed && !legacyDraft.finished) {
            const key = simKey(legacyDraft.seed, legacyDraft.nivel);
            const drafts = readDrafts();
            drafts[key] = legacyDraft;
            writeDrafts(drafts);
            const ts = legacyDraft.updatedAt ? Date.parse(legacyDraft.updatedAt) || Date.now() : Date.now();
            const existing = list.find(e => simKey(e.seed, e.nivel) === key);
            const entry = {
                seed: legacyDraft.seed,
                nivel: legacyDraft.nivel || 'misto',
                modo: legacyDraft.modo || 'prova',
                atualizadoEm: ts,
                status: 'andamento',
                respondidas: Object.keys(legacyDraft.answers || {}).length
            };
            if (existing) {
                Object.assign(existing, entry);
            } else {
                list.push({ id: list.length + 1, criadoEm: ts, acertos: -1, total: 80, ...entry });
            }
        }
        localStorage.removeItem(HISTORY_STORAGE_KEY);
        localStorage.removeItem(DRAFT_STORAGE_KEY);
    } catch (_) {}
    return writeSimulados(list, maxSimuladoId(list) + 1);
}

// ── Rascunhos (respostas da tentativa) por simulado ──────────────────────────
function readDrafts() {
    try {
        const parsed = JSON.parse(localStorage.getItem(DRAFTS_STORAGE_KEY) || '{}');
        return parsed && typeof parsed === 'object' && !Array.isArray(parsed) ? parsed : {};
    } catch (_) {
        return {};
    }
}

function writeDrafts(map) {
    try {
        localStorage.setItem(DRAFTS_STORAGE_KEY, JSON.stringify(map));
    } catch (_) {}
}

function readDraftFor(seed, nivel) {
    const draft = readDrafts()[simKey(seed, nivel)];
    return draft && draft.seed && !draft.finished ? draft : null;
}

function clearDraftFor(seed, nivel) {
    const drafts = readDrafts();
    const key = simKey(seed, nivel);
    if (key in drafts) {
        delete drafts[key];
        writeDrafts(drafts);
    }
}

function persistDraft() {
    if (!simState.seed) return;
    const key = simKey(simState.seed, simState.nivel);
    const drafts = readDrafts();
    if (simState.finished) {
        delete drafts[key];
        writeDrafts(drafts);
        return;
    }
    drafts[key] = { ...simState, updatedAt: new Date().toISOString() };
    writeDrafts(drafts);

    // Mantém o registro do cookie em dia (só grava quando algo visível mudou)
    const respondidas = Object.keys(simState.answers || {}).length;
    const entry = findSimulado(simState.seed, simState.nivel);
    if (!entry || entry.status !== 'andamento' || entry.respondidas !== respondidas || entry.modo !== simState.modo) {
        upsertSimulado({
            seed: simState.seed,
            nivel: simState.nivel,
            modo: simState.modo,
            status: 'andamento',
            respondidas,
            total: simData?.questoes?.length || entry?.total || 80
        });
    }
}

function latestInProgressSimulado() {
    return readSimulados()
        .filter(e => e.status === 'andamento')
        .toSorted((a, b) => b.atualizadoEm - a.atualizadoEm)[0] || null;
}

function resumeSimulado(entry) {
    const draft = readDraftFor(entry.seed, entry.nivel);
    return launchSimulado({
        seed: entry.seed,
        nivel: entry.nivel,
        modo: draft?.modo || entry.modo,
        resetAttempt: !draft,
        draft
    });
}

function confirmRemoveSimulado(entry) {
    const andamento = entry.status === 'andamento' && entry.respondidas > 0;
    openSimConfirmDialog({
        title: `Remover o Simulado ${entry.id} da lista?`,
        description: andamento
            ? `Você já respondeu ${entry.respondidas} questões dele. As respostas serão apagadas deste navegador.`
            : 'Ele sai da sua lista de simulados neste navegador.',
        confirmLabel: 'Remover',
        onConfirm: () => {
            removeSimulado(entry.seed, entry.nivel);
            refreshSavedDraftBanner();
            renderSimuladosList();
            const live = document.getElementById('live-status');
            if (live) live.textContent = `Simulado ${entry.id} removido da lista.`;
        }
    });
}

function refreshSavedDraftBanner() {
    const banner = document.getElementById('simulado-saved-banner');
    if (!banner) return;
    const entry = latestInProgressSimulado();
    if (!entry) {
        banner.hidden = true;
        return;
    }
    document.getElementById('saved-banner-title').textContent =
        `Simulado ${entry.id} em andamento`;
    const draft = readDraftFor(entry.seed, entry.nivel);
    const tempo = draft ? ` · ${formatClock(draft.elapsedSeconds || 0)} de prova` : '';
    document.getElementById('saved-banner-desc').textContent =
        `${entry.respondidas} de ${entry.total} respondidas · ${formatNivelCurto(entry.nivel)}${tempo}`;
    banner.hidden = false;
}

function formatDataHora(ms) {
    return new Date(ms).toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' });
}

function renderSimuladosList() {
    const card = document.getElementById('simulados-list-card');
    const listEl = document.getElementById('simulados-list');
    const toggleBtn = document.getElementById('btn-toggle-all-simulados');
    const countEl = document.getElementById('simulados-count');
    if (!card || !listEl) return;

    const all = readSimulados().toSorted((a, b) => b.atualizadoEm - a.atualizadoEm);
    if (all.length === 0) {
        card.hidden = true;
        listEl.replaceChildren();
        return;
    }
    card.hidden = false;
    if (countEl) {
        countEl.textContent = `${all.length} ${all.length === 1 ? 'simulado salvo' : 'simulados salvos'} neste navegador`;
    }

    const visible = simListExpanded ? all : all.slice(0, SIMULADOS_VISIBLE);
    const fragment = document.createDocumentFragment();

    visible.forEach(entry => {
        const li = document.createElement('li');
        const concluido = entry.status === 'concluido';
        const aprovado = concluido && entry.acertos >= 40;
        li.className = `simulado-item ${concluido ? (aprovado ? 'is-aprovado' : 'is-reprovado') : 'is-andamento'}`;

        const pct = entry.total > 0 ? Math.round((Math.max(0, entry.acertos) / entry.total) * 100) : 0;
        const statusChip = concluido
            ? (aprovado
                ? `<span class="status-chip status-chip-ok">${svgIcon('check-circle', 'icon-svg-sm')}Aprovado</span>`
                : `<span class="status-chip status-chip-err">${svgIcon('x-circle', 'icon-svg-sm')}Abaixo de 40</span>`)
            : `<span class="status-chip status-chip-progress">${svgIcon('clipboard', 'icon-svg-sm')}Em andamento</span>`;

        const resumo = concluido
            ? `<strong class="tabular">${entry.acertos} de ${entry.total}</strong> acertos (${pct}%)`
            : `<strong class="tabular">${entry.respondidas} de ${entry.total}</strong> respondidas${entry.acertos >= 0 ? ` · última nota <span class="tabular">${entry.acertos}/${entry.total}</span>` : ''}`;

        const barValue = concluido ? Math.max(0, entry.acertos) : entry.respondidas;

        li.innerHTML = `
            <div class="simulado-item-main">
                <div class="simulado-item-title">
                    <h4>Simulado ${escapeHtml(entry.id)}</h4>
                    ${statusChip}
                </div>
                <p class="simulado-item-meta">
                    ${entry.modo === 'treino' ? 'Modo estudo' : 'Modo prova'} · ${escapeHtml(formatNivelCurto(entry.nivel))} · gerado em ${escapeHtml(formatDataHora(entry.criadoEm))}
                </p>
                <div class="simulado-item-progress">
                    <progress max="${entry.total}" value="${barValue}" aria-hidden="true"></progress>
                    <span>${resumo}</span>
                </div>
            </div>
            <div class="simulado-item-actions">
                ${concluido
                    ? `<button type="button" class="btn btn-ghost btn-sm js-sim-redo">Refazer</button>`
                    : `<button type="button" class="btn btn-primary btn-sm js-sim-continue">Continuar</button>`}
                <button type="button" class="btn btn-ghost btn-sm icon-btn js-sim-remove" aria-label="Remover Simulado ${escapeHtml(entry.id)} da lista">
                    ${svgIcon('trash', 'icon-svg-sm')}
                </button>
            </div>
        `;

        li.querySelector('.js-sim-continue')?.addEventListener('click', () => resumeSimulado(entry));
        li.querySelector('.js-sim-redo')?.addEventListener('click', () => {
            launchSimulado({ seed: entry.seed, nivel: entry.nivel, modo: entry.modo, resetAttempt: true });
        });
        li.querySelector('.js-sim-remove')?.addEventListener('click', () => confirmRemoveSimulado(entry));
        fragment.appendChild(li);
    });

    listEl.replaceChildren(fragment);

    if (toggleBtn) {
        const hiddenCount = all.length - SIMULADOS_VISIBLE;
        toggleBtn.hidden = hiddenCount <= 0;
        toggleBtn.setAttribute('aria-expanded', simListExpanded ? 'true' : 'false');
        toggleBtn.textContent = simListExpanded ? 'Mostrar menos' : `Mostrar todos (${all.length})`;
    }
}

// ── Carregamento Determinístico do Simulado ──────────────────────────────────
async function startOrResumeSimuladoFromSeed(seed, nivel) {
    const draft = readDraftFor(seed, nivel);
    if (draft) {
        await launchSimulado({ seed, nivel, modo: draft.modo || 'prova', resetAttempt: false, draft });
    } else {
        const entry = findSimulado(seed, nivel);
        await launchSimulado({ seed, nivel, modo: entry?.modo || 'prova', resetAttempt: true });
    }
}

async function launchSimulado({ seed, nivel = 'misto', modo = 'prova', resetAttempt = true, draft = null }) {
    const errEl = document.getElementById('simulado-setup-error');
    const btnStart = document.getElementById('btn-iniciar-simulado');
    if (errEl) errEl.hidden = true;
    if (btnStart) {
        btnStart.disabled = true;
        btnStart.textContent = 'Preparando suas 80 questões…';
    }

    try {
        const params = new URLSearchParams({ seed, nivel });
        const res = await fetch(`/api/simulado?${params.toString()}`);
        if (!res.ok) throw new Error(`Não foi possível montar o simulado (HTTP ${res.status}).`);
        simData = await res.json();

        simMapFilter = 'all';
        document.querySelectorAll('#sim-map-filters .map-filter-btn').forEach(b => {
            b.setAttribute('aria-pressed', b.getAttribute('data-map-filter') === 'all' ? 'true' : 'false');
        });
        document.querySelectorAll('#sim-map-filters .js-graded-only').forEach(b => {
            b.hidden = true;
        });
        document.getElementById('btn-next-unanswered').hidden = false;

        if (!resetAttempt && draft && draft.seed === simData.seed) {
            simState = {
                seed: simData.seed,
                nivel: simData.nivel,
                modo: draft.modo || modo,
                currentIndex: Math.min(Math.max(0, draft.currentIndex || 0), simData.questoes.length - 1),
                answers: draft.answers || {},
                eliminated: draft.eliminated || {},
                flagged: draft.flagged || {},
                elapsedSeconds: draft.elapsedSeconds || 0,
                timerPaused: false,
                finished: false
            };
        } else {
            resetSimStateForCurrentBooklet(modo);
        }

        const shareParams = new URLSearchParams({
            simulado: simData.seed,
            sim_nivel: simData.nivel
        });
        const shareUrl = `${window.location.origin}${window.location.pathname}?${shareParams.toString()}`;
        window.history.replaceState(null, '', `${window.location.pathname}?${shareParams.toString()}`);

        document.getElementById('active-seed-url').textContent = shareUrl;
        document.getElementById('active-assinatura').textContent = `Caderno #${simData.assinatura}`;

        document.getElementById('simulado-setup-panel').hidden = true;
        document.getElementById('simulado-runner-panel').hidden = false;

        renderSimuladoRunner();
        startSimuladoTimer();
        persistDraft();

        const label = simuladoLabel(simData.seed, simData.nivel);
        document.title = `${label} | OABQ`;
        const labelEl = document.getElementById('active-sim-label');
        if (labelEl) labelEl.textContent = label;
    } catch (err) {
        if (errEl) {
            errEl.textContent = err.message || 'Não foi possível montar o simulado. Verifique a conexão com o servidor.';
            errEl.hidden = false;
        }
    } finally {
        if (btnStart) {
            btnStart.disabled = false;
            btnStart.textContent = 'Começar simulado';
        }
    }
}

function resetSimStateForCurrentBooklet(modoOverride = null) {
    simMapFilter = 'all';
    document.querySelectorAll('#sim-map-filters .map-filter-btn').forEach(b => {
        b.setAttribute('aria-pressed', b.getAttribute('data-map-filter') === 'all' ? 'true' : 'false');
    });
    document.querySelectorAll('#sim-map-filters .js-graded-only').forEach(b => {
        b.hidden = true;
    });
    document.getElementById('btn-next-unanswered').hidden = false;

    simState = {
        seed: simData.seed,
        nivel: simData.nivel,
        modo: modoOverride || simState.modo || 'prova',
        currentIndex: 0,
        answers: {},
        eliminated: {},
        flagged: {},
        elapsedSeconds: 0,
        timerPaused: false,
        finished: false
    };
    const resBanner = document.getElementById('simulado-result-banner');
    resBanner.hidden = true;
    resBanner.classList.remove('is-approved', 'is-failed');
    document.getElementById('btn-finish-simulado').hidden = false;
    document.getElementById('btn-pause-timer').hidden = false;
    setPauseLabel(false);
    document.getElementById('btn-pause-timer').setAttribute('aria-pressed', 'false');
    persistDraft();
}

// ── Cronômetro Oficial de 5 Horas ────────────────────────────────────────────
function startSimuladoTimer() {
    stopSimuladoTimer();
    updateTimerDisplay();
    if (simState.finished) return;

    simTimerInterval = setInterval(() => {
        if (simState.timerPaused || simState.finished) return;
        simState.elapsedSeconds += 1;
        updateTimerDisplay();
        if (simState.elapsedSeconds % 10 === 0) {
            persistDraft();
        }
    }, 1000);
}

function stopSimuladoTimer() {
    if (simTimerInterval) {
        clearInterval(simTimerInterval);
        simTimerInterval = null;
    }
}

function updateTimerDisplay() {
    const timerEl = document.getElementById('sim-timer');
    if (!timerEl || !simData) return;
    const totalDur = simData.duracao_segundos || (5 * 3600);
    const remaining = Math.max(0, totalDur - simState.elapsedSeconds);
    timerEl.textContent = formatClock(remaining);
}

// ── Renderização da Questão Ativa e Folha de Respostas ───────────────────────
function renderSimuladoRunner() {
    if (!simData || !Array.isArray(simData.questoes) || simData.questoes.length === 0) return;

    const answeredCount = Object.keys(simState.answers).length;
    const total = simData.questoes.length;
    document.getElementById('sim-progress-text').textContent = `${answeredCount} de ${total}`;
    document.getElementById('sim-progress-bar').max = total;
    document.getElementById('sim-progress-bar').value = answeredCount;

    const nextBlankBtn = document.getElementById('btn-next-unanswered');
    if (nextBlankBtn) {
        nextBlankBtn.hidden = simState.finished || answeredCount >= total;
    }

    renderActiveSimQuestion();
    renderSimAnswerMap();
}

function getCorrectLetter(q) {
    const found = (q.alternativas || []).find(a => Boolean(a.is_correta ?? a.correta));
    return found ? found.letra : null;
}

function renderActiveSimQuestion() {
    const container = document.getElementById('sim-question-container');
    const q = simData.questoes[simState.currentIndex];
    if (!container || !q) return;

    const num = q.numero_caderno;
    const chosen = simState.answers[num] || null;
    const struck = new Set(simState.eliminated[num] || []);
    const isFlagged = Boolean(simState.flagged[num]);
    const showFeedback = simState.finished || (simState.modo === 'treino' && Boolean(chosen));
    const correctLetter = getCorrectLetter(q);
    const nivelKey = (q.nivel || '').toLowerCase();

    const topicosHtml = (q.topicos || [])
        .map(t => `<span class="badge badge-topico">${escapeHtml(typeof t === 'string' ? t : t.nome)}</span>`)
        .join('');

    const orderedAlts = (q.alternativas || []).toSorted((a, b) =>
        String(a.letra || '').localeCompare(String(b.letra || ''))
    );

    const altsHtml = orderedAlts.map(alt => {
        const letra = alt.letra;
        const isSelected = chosen === letra;
        const isRight = letra === correctLetter;
        const isEliminated = struck.has(letra) && !showFeedback;

        let classes = 'alternativa js-sim-alt';
        let badgeHtml = '';

        if (showFeedback) {
            if (isRight) {
                classes += ' alternativa-correta';
                badgeHtml = `<span class="alt-badge-correta">${isSelected ? 'Sua resposta · Correta' : 'Gabarito oficial'}</span>`;
            } else if (isSelected) {
                classes += ' alternativa-errada';
                badgeHtml = `<span class="alt-badge-errada">Sua marcação</span>`;
            }
        } else if (isSelected) {
            classes += ' sim-selected';
        }

        return `
            <div class="sim-alt-row ${isEliminated ? 'eliminated' : ''}">
                <button type="button" class="${classes}" data-letra="${escapeHtml(letra)}"
                        aria-pressed="${isSelected ? 'true' : 'false'}">
                    <span class="alt-letra">${escapeHtml(letra)}</span>
                    <span class="alt-texto">${escapeHtml(alt.texto)}</span>
                    ${badgeHtml}
                </button>
                ${!showFeedback ? `
                <button type="button" class="btn-strike js-sim-strike" data-letra="${escapeHtml(letra)}"
                        aria-pressed="${struck.has(letra) ? 'true' : 'false'}"
                        aria-label="${struck.has(letra) ? 'Desfazer risco na alternativa' : 'Riscar alternativa'} ${escapeHtml(letra)}">
                    ${svgIcon('scissors', 'icon-svg-sm')}
                </button>` : ''}
            </div>
        `;
    }).join('');

    let feedbackHtml = '';
    if (showFeedback && q.comentario) {
        const refsItems = (q.referencias || []).map(r => `
            <li>
                ${r.titulo ? `<strong>${escapeHtml(r.titulo)}</strong>` : ''}
                ${r.autores ? ` — ${escapeHtml(r.autores)}` : ''}
            </li>`).join('');

        const statusHeadline = chosen === correctLetter
            ? `Você acertou! Resposta: letra ${escapeHtml(correctLetter)}`
            : (chosen
                ? `Não foi dessa vez — você marcou ${escapeHtml(chosen)}; a correta é ${escapeHtml(correctLetter)}`
                : `Em branco — a correta é a letra ${escapeHtml(correctLetter)}`);

        feedbackHtml = `
            <div class="comentario-box">
                <div class="comentario-label">${statusHeadline}</div>
                <div class="js-comentario-texto">${renderParagraphs(q.comentario)}</div>
            </div>
            ${refsItems ? `
            <div class="referencias-box">
                <h4>Dispositivos legais e precedentes citados</h4>
                <ul>${refsItems}</ul>
            </div>` : ''}
        `;
    }

    container.innerHTML = `
        <div class="sim-q-header">
            <div>
                <span class="sim-q-number">Questão ${String(num).padStart(2, '0')} de ${simData.questoes.length}</span>
            </div>
            <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
                ${!simState.finished ? `
                <button type="button" id="btn-flag-question" class="btn btn-ghost btn-sm btn-flag"
                        aria-pressed="${isFlagged ? 'true' : 'false'}">
                    ${svgIcon('flag', 'icon-svg-sm')}
                    <span>${isFlagged ? 'Marcada para revisar' : 'Revisar depois'}</span>
                </button>` : ''}
            </div>
        </div>

        <div class="meta-badges">
            <span class="badge badge-area">${escapeHtml(q.area)}</span>
            <span class="badge badge-${escapeHtml(nivelKey)}">${escapeHtml(formatNivel(q.nivel))}</span>
            ${topicosHtml}
        </div>

        <div class="enunciado-box">${renderParagraphs(q.enunciado)}</div>

        <div class="alternativas">
            <h3>${showFeedback ? 'Correção' : 'Qual alternativa está correta?'}</h3>
            <div class="alternativas-list">${altsHtml}</div>
        </div>

        ${feedbackHtml}

        <div class="sim-nav-footer">
            <button type="button" id="btn-sim-prev" class="btn btn-ghost" ${simState.currentIndex <= 0 ? 'disabled' : ''}>
                Questão anterior
            </button>
            <span class="sim-nav-area">${escapeHtml(q.area)}</span>
            <button type="button" id="btn-sim-next" class="btn btn-primary" ${simState.currentIndex >= simData.questoes.length - 1 ? 'disabled' : ''}>
                Próxima questão
            </button>
        </div>
    `;

    container.querySelectorAll('.js-sim-alt').forEach(btn => {
        btn.addEventListener('click', () => {
            if (simState.finished) return;
            if (simState.modo === 'treino' && simState.answers[num]) return;
            const letra = btn.getAttribute('data-letra');
            if (simState.modo === 'prova' && simState.answers[num] === letra) {
                delete simState.answers[num];
            } else {
                simState.answers[num] = letra;
            }
            persistDraft();
            renderSimuladoRunner();
        });
    });

    container.querySelectorAll('.js-sim-strike').forEach(btn => {
        btn.addEventListener('click', () => {
            if (simState.finished) return;
            const letra = btn.getAttribute('data-letra');
            const set = new Set(simState.eliminated[num] || []);
            if (set.has(letra)) set.delete(letra);
            else set.add(letra);
            simState.eliminated[num] = Array.from(set);
            persistDraft();
            renderActiveSimQuestion();
        });
    });

    container.querySelector('#btn-flag-question')?.addEventListener('click', () => {
        if (simState.finished) return;
        if (simState.flagged[num]) delete simState.flagged[num];
        else simState.flagged[num] = true;
        persistDraft();
        renderSimuladoRunner();
    });

    container.querySelector('#btn-sim-prev')?.addEventListener('click', () => {
        if (simState.currentIndex > 0) {
            simState.currentIndex -= 1;
            persistDraft();
            renderSimuladoRunner();
        }
    });

    container.querySelector('#btn-sim-next')?.addEventListener('click', () => {
        if (simState.currentIndex < simData.questoes.length - 1) {
            simState.currentIndex += 1;
            persistDraft();
            renderSimuladoRunner();
        }
    });
}

function renderSimAnswerMap() {
    const grid = document.getElementById('sim-map-grid');
    if (!grid || !simData) return;

    const fragment = document.createDocumentFragment();
    simData.questoes.forEach((q, idx) => {
        const num = q.numero_caderno;
        const chosen = simState.answers[num];
        const flagged = Boolean(simState.flagged[num]);
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'map-cell';
        btn.textContent = String(num).padStart(2, '0');

        const showResult = simState.finished || (simState.modo === 'treino' && Boolean(chosen));
        const correct = getCorrectLetter(q);
        const isCorrect = Boolean(chosen && chosen === correct);

        if (idx === simState.currentIndex) btn.classList.add('is-current');

        if (showResult) {
            if (isCorrect) btn.classList.add('is-correct');
            else btn.classList.add('is-wrong');
        } else {
            if (chosen) btn.classList.add('is-answered');
            if (flagged) btn.classList.add('is-flagged');
        }

        // Destaque visual conforme filtro selecionado na folha de respostas
        let matchesFilter = true;
        if (simMapFilter === 'blank') matchesFilter = !chosen;
        else if (simMapFilter === 'flagged') matchesFilter = flagged;
        else if (simMapFilter === 'wrong') matchesFilter = showResult && !isCorrect;
        else if (simMapFilter === 'correct') matchesFilter = showResult && isCorrect;

        if (!matchesFilter) {
            btn.classList.add('is-dimmed');
        }

        btn.setAttribute(
            'aria-label',
            `Questão ${num}, ${q.area}${chosen ? `, marcada ${chosen}` : ', em branco'}${flagged ? ', marcada para revisão' : ''}`
        );
        btn.addEventListener('click', () => {
            simState.currentIndex = idx;
            persistDraft();
            renderSimuladoRunner();
        });
        fragment.appendChild(btn);
    });

    grid.replaceChildren(fragment);
}

// ── Correção Final e Boletim nas 20 Disciplinas ──────────────────────────────
function finalizeSimulado() {
    if (!simData || simState.finished) return;
    simState.finished = true;
    stopSimuladoTimer();
    clearDraftFor(simState.seed, simState.nivel);

    document.querySelectorAll('#sim-map-filters .js-graded-only').forEach(b => {
        b.hidden = false;
    });
    document.getElementById('btn-next-unanswered').hidden = true;

    let acertos = 0;
    const porDisciplina = new Map();

    for (const faixa of (simData.faixas_caderno || [])) {
        porDisciplina.set(faixa.area, { total: faixa.fim - faixa.ini + 1, acertos: 0 });
    }

    for (const q of simData.questoes) {
        const num = q.numero_caderno;
        const chosen = simState.answers[num] || null;
        const correct = getCorrectLetter(q);
        const acertou = Boolean(chosen && chosen === correct);
        if (acertou) acertos += 1;

        if (!porDisciplina.has(q.area)) {
            porDisciplina.set(q.area, { total: 0, acertos: 0 });
        }
        const entry = porDisciplina.get(q.area);
        if (!(simData.faixas_caderno || []).some(f => f.area === q.area)) {
            entry.total += 1;
        }
        if (acertou) entry.acertos += 1;
    }

    const metaAprovacao = simData.aprovacao_minima || 40;
    const aprovado = acertos >= metaAprovacao;
    const pct = ((acertos / simData.questoes.length) * 100).toFixed(1);

    upsertSimulado({
        seed: simData.seed,
        nivel: simData.nivel,
        modo: simState.modo,
        status: 'concluido',
        respondidas: Object.keys(simState.answers).length,
        acertos,
        total: simData.questoes.length
    });

    document.getElementById('btn-finish-simulado').hidden = true;
    document.getElementById('btn-pause-timer').hidden = true;

    const rowsHtml = Array.from(porDisciplina.entries()).map(([area, st]) => {
        const p = st.total > 0 ? Math.round((st.acertos / st.total) * 100) : 0;
        return `
            <tr>
                <td>${escapeHtml(area)}</td>
                <td class="tabular"><strong>${st.acertos} de ${st.total}</strong></td>
                <td class="tabular">${p}%</td>
            </tr>
        `;
    }).join('');

    const resultBanner = document.getElementById('simulado-result-banner');
    resultBanner.classList.remove('is-approved', 'is-failed');
    resultBanner.classList.add(aprovado ? 'is-approved' : 'is-failed');
    resultBanner.innerHTML = `
        <div class="sim-result-header">
            <div>
                <div class="sim-score-big ${aprovado ? 'status-aprovado' : 'status-reprovado'}">
                    ${acertos} de ${simData.questoes.length} acertos (${pct}%)
                </div>
                <p style="margin-top:4px;font-size:0.96rem;color:var(--text-secondary);">
                    ${aprovado
                        ? `Parabéns! Com essa nota você passaria na 1ª Fase (mínimo de ${metaAprovacao} acertos).`
                        : `Faltaram ${metaAprovacao - acertos} ${metaAprovacao - acertos === 1 ? 'acerto' : 'acertos'} para chegar aos ${metaAprovacao} exigidos na 1ª Fase. Veja abaixo em quais disciplinas focar.`}
                    Tempo total: <strong class="tabular">${formatClock(simState.elapsedSeconds)}</strong>.
                </p>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
                <button type="button" id="btn-result-repeat-seed" class="btn btn-ghost">
                    Refazer este simulado
                </button>
                <button type="button" id="btn-result-new-seed" class="btn btn-primary">
                    Fazer um novo simulado
                </button>
            </div>
        </div>

        <details>
            <summary style="cursor:pointer;font-weight:600;color:var(--accent);margin-bottom:0.75rem;">
                Ver desempenho por disciplina
            </summary>
            <div style="overflow-x:auto;">
                <table class="data-table">
                    <caption>Desempenho por disciplina — ${escapeHtml(simuladoLabel(simData.seed, simData.nivel))}</caption>
                    <thead>
                        <tr>
                            <th scope="col">Disciplina</th>
                            <th scope="col">Acertos</th>
                            <th scope="col">Aproveitamento</th>
                        </tr>
                    </thead>
                    <tbody>${rowsHtml}</tbody>
                </table>
            </div>
        </details>
    `;
    resultBanner.hidden = false;

    resultBanner.querySelector('#btn-result-repeat-seed')?.addEventListener('click', () => {
        resetSimStateForCurrentBooklet();
        renderSimuladoRunner();
        startSimuladoTimer();
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });

    resultBanner.querySelector('#btn-result-new-seed')?.addEventListener('click', () => {
        launchSimulado({
            seed: generateUniqueSeed(simState.nivel),
            nivel: simState.nivel,
            modo: simState.modo,
            resetAttempt: true
        });
    });

    renderSimuladoRunner();
    resultBanner.focus();
}
