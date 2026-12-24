import { NinadaChantEngine } from './ninada-audio.js';
import { ReverseDhatuTracer } from './reverse-trace.js';

const PURUSHAS = [
  { key: 'prathama', deva: 'प्रथमः', en: '3rd · Prathama' },
  { key: 'madhyama', deva: 'मध्यमः', en: '2nd · Madhyama' },
  { key: 'uttama',   deva: 'उत्तमः',  en: '1st · Uttama' },
];

const VACANAS = ['ekavacana', 'dvivacana', 'bahuvacana'];
const LAKARA_ORDER = ['laṭ', 'laṅ', 'lṛṭ', 'loṭ', 'vidhiliṅ'];

const audio = new NinadaChantEngine();

const state = {
  data: null,
  selectedGana: 'all',
  searchQuery: '',
  dhatuId: 'bhū',
  lakara: 'laṭ',
  selectedSlot: 'prathama:ekavacana',
  speakingSlot: null,
  isChantingAll: false,
  chantToken: 0,
  rate: 1.0,
  practiceMode: false,
  revealedSlots: new Set(),
};

const els = {
  voiceStatus: document.getElementById('voiceStatus'),
  voiceStatusText: document.getElementById('voiceStatusText'),
  rootSearch: document.getElementById('rootSearch'),
  ganaFilter: document.getElementById('ganaFilter'),
  rootList: document.getElementById('rootList'),
  heroDeva: document.getElementById('heroDeva'),
  heroIast: document.getElementById('heroIast'),
  heroMeaning: document.getElementById('heroMeaning'),
  heroTags: document.getElementById('heroTags'),
  chantBtn: document.getElementById('chantBtn'),
  chantLabel: document.getElementById('chantLabel'),
  practiceBtn: document.getElementById('practiceBtn'),
  lakaraBar: document.getElementById('lakaraBar'),
  derivationFlow: document.getElementById('derivationFlow'),
  waveMeter: document.getElementById('waveMeter'),
  matrixBody: document.getElementById('matrixBody'),
  chantRibbon: document.getElementById('chantRibbon'),
};

// Build 12 hairline wave bars
const waveBars = [];
for (let i = 0; i < 12; i++) {
  const bar = document.createElement('span');
  bar.className = 'wave-bar';
  els.waveMeter.appendChild(bar);
  waveBars.push(bar);
}

let waveRaf = null;
function tickWave() {
  const freq = audio.getFrequencyData();
  if (freq && state.speakingSlot) {
    els.waveMeter.classList.add('active');
    for (let i = 0; i < waveBars.length; i++) {
      const v = (freq[i + 1] || 0) / 255;
      const scale = Math.max(0.14, Math.min(1, 0.16 + v * 0.95));
      waveBars[i].style.transform = `scaleY(${scale.toFixed(3)})`;
    }
    waveRaf = requestAnimationFrame(tickWave);
  } else {
    els.waveMeter.classList.remove('active');
    for (const bar of waveBars) bar.style.transform = 'scaleY(0.14)';
    waveRaf = null;
  }
}

audio.onStatus((st) => {
  if (st.phase) els.voiceStatus.dataset.phase = st.phase;
  if (st.message) els.voiceStatusText.textContent = st.message;
  if ('activeId' in st) {
    state.speakingSlot = st.activeId;
    updateSpeakingHighlight();
    if (st.activeId && !waveRaf) {
      waveRaf = requestAnimationFrame(tickWave);
    }
  }
});

function currentDhatu() {
  return state.data.dhatus.find((d) => d.id === state.dhatuId) || state.data.dhatus[0];
}

function currentParadigm() {
  const d = currentDhatu();
  return d.lakaras[state.lakara] || d.lakaras[Object.keys(d.lakaras)[0]];
}

function getSlotForm(slotKey) {
  const [p, v] = slotKey.split(':');
  return currentParadigm().forms[p][v];
}

function stopChant() {
  state.chantToken++;
  state.isChantingAll = false;
  audio.stop();
  els.chantLabel.textContent = 'Chant Paradigm';
  if (els.chantRibbon) {
    els.chantRibbon.classList.remove('active');
    els.chantRibbon.style.transform = 'scaleX(0)';
  }
}

function renderGanaFilter() {
  const ganas = ['all', ...Array.from(new Set(state.data.dhatus.map((d) => d.gana))).sort((a, b) => a - b)];
  els.ganaFilter.innerHTML = '';
  for (const g of ganas) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = `gana-btn${state.selectedGana === g ? ' active' : ''}`;
    btn.textContent = g === 'all' ? 'All' : `G${g}`;
    btn.title = g === 'all' ? 'All 10 gaṇas' : `Gaṇa ${g}`;
    btn.addEventListener('click', () => {
      state.selectedGana = g;
      renderGanaFilter();
      renderRootList();
    });
    els.ganaFilter.appendChild(btn);
  }
}

function renderRootList() {
  const q = state.searchQuery.trim().toLowerCase();
  const filtered = state.data.dhatus.filter((d) => {
    if (state.selectedGana !== 'all' && d.gana !== state.selectedGana) return false;
    if (!q) return true;
    return (
      d.iast.toLowerCase().includes(q) ||
      d.deva.includes(q) ||
      d.meaning.toLowerCase().includes(q) ||
      d.ganaName.toLowerCase().includes(q)
    );
  });

  els.rootList.innerHTML = '';
  for (const d of filtered) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.role = 'option';
    btn.ariaSelected = String(d.id === state.dhatuId);
    btn.className = `root-item${d.id === state.dhatuId ? ' active' : ''}`;
    btn.innerHTML = `
      <span class="root-item-left">
        <span class="root-deva">√${d.deva}</span>
        <span class="root-iast">${d.iast}</span>
      </span>
      <span class="root-meaning">${d.meaning}</span>
    `;
    btn.addEventListener('click', () => selectDhatu(d.id));
    els.rootList.appendChild(btn);
  }
}

function renderHeader() {
  const d = currentDhatu();
  const p = currentParadigm();
  els.heroDeva.textContent = `√${d.deva}`;
  els.heroIast.textContent = d.iast;
  els.heroMeaning.textContent = d.meaning;
  els.heroDeva.classList.remove('hero-animate');
  void els.heroDeva.offsetWidth;
  els.heroDeva.classList.add('hero-animate');
  els.heroTags.innerHTML = `
    <span>Gaṇa ${d.gana} (${d.ganaName})</span>
    <span class="root-meta-sep" aria-hidden="true">&middot;</span>
    <span>Stem ${p.stemDeva || d.deva} (${p.stemIast || d.iast})</span>
    <span class="root-meta-sep" aria-hidden="true">&middot;</span>
    <span>${p.pada}</span>
  `;

  els.lakaraBar.innerHTML = '';
  for (const lk of LAKARA_ORDER) {
    if (!d.lakaras[lk]) continue;
    const meta = state.data.lakaraMeta[lk];
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.role = 'tab';
    btn.ariaSelected = String(state.lakara === lk);
    btn.className = `lakara-tab${state.lakara === lk ? ' active' : ''}`;
    btn.innerHTML = `<span class="lakara-deva">${meta.deva}</span><span class="lakara-en">${meta.en}</span>`;
    btn.addEventListener('click', () => selectLakara(lk));
    els.lakaraBar.appendChild(btn);
  }
}

function renderDerivation() {
  const d = currentDhatu();
  const p = currentParadigm();
  const form = getSlotForm(state.selectedSlot);

  const hasSplit = Boolean(form.suffixIast && form.baseIast);
  const steps = [];
  steps.push(`
    <div class="morph-step morph-root animate-morph" style="--step:0">
      <span class="m-label">Dhātu</span>
      <span class="m-deva">√${d.deva}</span>
      <span class="m-iast">${d.iast}</span>
    </div>
  `);

  if (hasSplit) {
    steps.push(`<span class="morph-op animate-op" style="--step:0.5" aria-hidden="true">→</span>`);
    steps.push(`
      <div class="morph-step morph-stem animate-morph" style="--step:1">
        <span class="m-label">Aṅga (Stem)</span>
        <span class="m-deva">${form.baseDeva}</span>
        <span class="m-iast">${form.baseIast}</span>
      </div>
    `);
    steps.push(`<span class="morph-op animate-op" style="--step:1.5" aria-hidden="true">+</span>`);
    steps.push(`
      <div class="morph-step morph-end animate-morph" style="--step:2">
        <span class="m-label">Tiṅ</span>
        <span class="m-deva">${form.suffixDeva}</span>
        <span class="m-iast">-${form.suffixIast}</span>
      </div>
    `);
  }

  steps.push(`<span class="morph-op animate-op" style="--step:${hasSplit ? 2.5 : 0.5}" aria-hidden="true">=</span>`);
  steps.push(`
    <div class="morph-step morph-result animate-morph" style="--step:${hasSplit ? 3 : 1}">
      <span class="m-label">Rūpa</span>
      <span class="m-deva">${form.deva}</span>
      <span class="m-iast">${form.iast}</span>
    </div>
  `);

  els.derivationFlow.innerHTML = steps.join('');
}

function renderMatrix() {
  const p = currentParadigm();
  els.matrixBody.innerHTML = '';
  let idx = 0;

  for (const row of PURUSHAS) {
    const rowEl = document.createElement('div');
    rowEl.className = 'matrix-row';

    const labelEl = document.createElement('div');
    labelEl.className = 'row-label';
    labelEl.innerHTML = `
      <span class="row-label-deva">${row.deva}</span>
      <span class="row-label-en">${row.en}</span>
    `;
    rowEl.appendChild(labelEl);

    for (const vac of VACANAS) {
      idx++;
      const slotKey = `${row.key}:${vac}`;
      const form = p.forms[row.key][vac];
      const cell = document.createElement('button');
      cell.type = 'button';
      cell.dataset.slot = slotKey;

      const isMasked = state.practiceMode && !state.revealedSlots.has(slotKey);
      const isRevealed = state.practiceMode && state.revealedSlots.has(slotKey);
      cell.className = [
        'form-cell',
        'animate-in',
        state.selectedSlot === slotKey ? 'selected' : '',
        state.speakingSlot === slotKey ? 'speaking' : '',
        isMasked ? 'masked' : '',
        isRevealed ? 'revealed' : '',
      ].filter(Boolean).join(' ');
      cell.style.setProperty('--index', String(idx - 1));

      const iastHtml = form.suffixIast
        ? `${form.baseIast}<span class="suf">${form.suffixIast}</span>`
        : form.iast;

      cell.innerHTML = `
        <div class="cell-top">
          <span class="cell-key">${idx}</span>
          <svg width="13" height="13" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" style="color:var(--ink-muted)" aria-hidden="true">
            <polygon points="3,6 6.5,6 10,3 10,13 6.5,10 3,10"></polygon>
            <path d="M12.5 5.5a3.5 3.5 0 0 1 0 5"></path>
          </svg>
        </div>
        <div class="cell-deva">${form.deva}</div>
        <div class="cell-iast">${iastHtml}</div>
        <span class="cell-ring" aria-hidden="true"></span>
        <span class="cell-progress" aria-hidden="true"></span>
      `;

      cell.addEventListener('click', () => handleCellClick(slotKey));
      rowEl.appendChild(cell);
    }

    els.matrixBody.appendChild(rowEl);
  }
}

function updateSpeakingHighlight() {
  for (const el of els.matrixBody.querySelectorAll('.form-cell')) {
    const slot = el.dataset.slot;
    el.classList.toggle('speaking', slot === state.speakingSlot);
    el.classList.toggle('selected', slot === state.selectedSlot);
  }
}

async function handleCellClick(slotKey) {
  stopChant();
  state.selectedSlot = slotKey;
  if (state.practiceMode) {
    state.revealedSlots.add(slotKey);
    const cell = els.matrixBody.querySelector(`[data-slot="${slotKey}"]`);
    if (cell) {
      cell.classList.remove('masked');
      cell.classList.add('revealed');
    }
  }
  renderDerivation();
  updateSpeakingHighlight();
  const form = getSlotForm(slotKey);
  try {
    await audio.speak(form.deva, { id: slotKey, rate: state.rate });
  } catch (err) {
    console.error('Ninada speak error:', err);
  }
}

async function chantFullParadigm() {
  if (state.isChantingAll) {
    stopChant();
    return;
  }
  stopChant();
  state.isChantingAll = true;
  const myToken = ++state.chantToken;
  els.chantLabel.textContent = 'Stop Chant';

  const slots = [];
  for (const row of PURUSHAS) {
    for (const vac of VACANAS) slots.push(`${row.key}:${vac}`);
  }

  // In Vāgdhenu mode, chant the full 9-form paradigm as a single metrical 3-pāda Sanskrit verse
  if (audio.engine === 'vagdhenu') {
    const p = currentParadigm();
    const verse = PURUSHAS
      .map((row) => VACANAS.map((v) => p.forms[row.key][v].deva).join(' '))
      .join(' । ') + ' ॥';

    state.selectedSlot = slots[0];
    renderDerivation();
    updateSpeakingHighlight();

    try {
      const buf = await audio.synthesizeBuffer(verse, 'vagdhenu');
      if (myToken !== state.chantToken) return;
      const totalMs = (buf.duration / state.rate) * 1000;
      const stepMs = totalMs / slots.length;
      const timers = slots.map((slotKey, i) =>
        setTimeout(() => {
          if (myToken !== state.chantToken) return;
          state.selectedSlot = slotKey;
          state.speakingSlot = slotKey;
          if (state.practiceMode) {
            state.revealedSlots.add(slotKey);
            const cell = els.matrixBody.querySelector(`[data-slot="${slotKey}"]`);
            if (cell) {
              cell.classList.remove('masked');
              cell.classList.add('revealed');
            }
          }
          if (els.chantRibbon) {
            els.chantRibbon.classList.add('active');
            els.chantRibbon.style.transform = `scaleX(${((i + 1) / slots.length).toFixed(4)})`;
          }
          renderDerivation();
          updateSpeakingHighlight();
        }, Math.round(i * stepMs))
      );
      await audio.speak(verse, { id: slots[0], rate: state.rate });
      timers.forEach(clearTimeout);
    } catch (err) {
      console.error('Vāgdhenu chant error:', err);
    }
    if (myToken === state.chantToken) {
      state.isChantingAll = false;
      els.chantLabel.textContent = 'Chant Paradigm';
    }
    return;
  }

  for (let i = 0; i < slots.length; i++) {
    if (myToken !== state.chantToken) break;
    const slotKey = slots[i];
    if (els.chantRibbon) {
      els.chantRibbon.classList.add('active');
      els.chantRibbon.style.transform = `scaleX(${((i + 1) / slots.length).toFixed(4)})`;
    }
    state.selectedSlot = slotKey;
    if (state.practiceMode) {
      state.revealedSlots.add(slotKey);
      const cell = els.matrixBody.querySelector(`[data-slot="${slotKey}"]`);
      if (cell) {
        cell.classList.remove('masked');
        cell.classList.add('revealed');
      }
    }
    renderDerivation();
    updateSpeakingHighlight();

    // Prefetch next form in background while speaking current form
    if (i + 1 < slots.length) {
      audio.prefetch(getSlotForm(slots[i + 1]).deva);
    }

    try {
      const completed = await audio.speak(getSlotForm(slotKey).deva, { id: slotKey, rate: state.rate });
      if (!completed || myToken !== state.chantToken) break;
      await new Promise((r) => setTimeout(r, 260));
    } catch (err) {
      console.error('Chant error:', err);
      break;
    }
  }

  if (myToken === state.chantToken) {
    state.isChantingAll = false;
    els.chantLabel.textContent = 'Chant Paradigm';
  }
}

function selectDhatu(id) {
  stopChant();
  state.dhatuId = id;
  state.revealedSlots.clear();
  state.selectedSlot = 'prathama:ekavacana';
  renderRootList();
  renderHeader();
  renderDerivation();
  renderMatrix();
}

function selectLakara(lk) {
  const prevIdx = LAKARA_ORDER.indexOf(state.lakara);
  const nextIdx = LAKARA_ORDER.indexOf(lk);
  const shiftX = nextIdx >= prevIdx ? '14px' : '-14px';
  stopChant();
  state.lakara = lk;
  state.revealedSlots.clear();
  state.selectedSlot = 'prathama:ekavacana';
  renderHeader();
  renderDerivation();
  renderMatrix();
  for (const el of els.matrixBody.querySelectorAll('.form-cell')) {
    el.style.setProperty('--shift-x', shiftX);
  }
}

function togglePractice() {
  stopChant();
  state.practiceMode = !state.practiceMode;
  state.revealedSlots.clear();
  els.practiceBtn.classList.toggle('active', state.practiceMode);
  els.practiceBtn.ariaPressed = String(state.practiceMode);
  renderMatrix();
}

let tracer = null;

function setStudioMode(mode) {
  const isTrace = mode === 'trace';
  const conjWs = document.getElementById('conjugateWorkspace');
  const traceWs = document.getElementById('traceWorkspace');
  const btnConj = document.getElementById('modeConjugateBtn');
  const btnTrace = document.getElementById('modeTraceBtn');
  if (conjWs) conjWs.hidden = isTrace;
  if (traceWs) traceWs.hidden = !isTrace;
  if (btnConj) {
    btnConj.classList.toggle('active', !isTrace);
    btnConj.setAttribute('aria-selected', String(!isTrace));
  }
  if (btnTrace) {
    btnTrace.classList.toggle('active', isTrace);
    btnTrace.setAttribute('aria-selected', String(isTrace));
  }
  if (isTrace) {
    stopChant();
    document.getElementById('traceFormInput')?.focus();
  }
}

function renderTraceResults() {
  const formEl = document.getElementById('traceFormInput');
  const ctxEl = document.getElementById('traceContextInput');
  const outEl = document.getElementById('traceResults');
  if (!formEl || !outEl || !tracer) return;

  const form = formEl.value.trim();
  const ctx = ctxEl ? ctxEl.value.trim() : '';
  outEl.textContent = '';

  if (!form) {
    const empty = document.createElement('div');
    empty.className = 'trace-empty';
    empty.textContent = 'Enter a verb form or pick an example above.';
    outEl.appendChild(empty);
    return;
  }

  const hits = tracer.trace(form, ctx, 5);
  if (hits.length === 0) {
    const empty = document.createElement('div');
    empty.className = 'trace-empty';
    empty.textContent = `No matching dhātu found for "${form}". Try a conjugated tiṅanta form in Devanagari or IAST.`;
    outEl.appendChild(empty);
    return;
  }

  hits.forEach((hit, idx) => {
    const card = document.createElement('article');
    card.className = `trace-result-card${idx === 0 ? ' is-top' : ''}`;

    const top = document.createElement('div');
    top.className = 'trace-result-top';

    const heading = document.createElement('div');
    heading.className = 'trace-root-heading';

    const deva = document.createElement('span');
    deva.className = 'trace-root-deva';
    deva.textContent = hit.upasargaDeva ? `${hit.upasargaDeva} + √${hit.dhatuDeva}` : `√${hit.dhatuDeva}`;

    const iast = document.createElement('span');
    iast.className = 'trace-root-iast';
    iast.textContent = hit.upasarga ? `${hit.upasarga} + √${hit.dhatu}` : `√${hit.dhatu}`;

    heading.append(deva, iast);

    const pct = Math.round(hit.probability * 100);
    const probWrap = document.createElement('div');
    probWrap.className = 'trace-prob-wrap';
    probWrap.innerHTML = `<div class="trace-prob-bar"><div class="trace-prob-fill" style="width:${pct}%"></div></div><strong>${pct}%</strong>`;

    top.append(heading, probWrap);

    const meaning = document.createElement('p');
    meaning.className = 'trace-meaning';
    meaning.textContent = hit.effectiveMeaning;

    const metaRow = document.createElement('div');
    metaRow.className = 'trace-meta-row';
    const lkMeta = state.data?.lakaraMeta?.[hit.lakara];
    const metaText = document.createElement('span');
    metaText.textContent = [
      `${hit.lakara}${lkMeta ? ` (${lkMeta.en})` : ''}`,
      `${hit.purusha} · ${hit.vacana}`,
      `Gaṇa ${hit.gana} (${hit.ganaName})`,
      hit.pada,
    ].join(' · ');
    metaRow.appendChild(metaText);
    if (hit.idiomaticShift) {
      const badge = document.createElement('span');
      badge.className = 'trace-exception';
      badge.textContent = 'Idiomatic upasarga shift';
      metaRow.appendChild(badge);
    }

    const foot = document.createElement('div');
    foot.className = 'trace-result-foot';

    const reasons = document.createElement('span');
    reasons.className = 'trace-reasons';
    reasons.textContent = hit.reasons.join(' · ');

    const openInMatrix = () => {
      state.dhatuId = hit.dhatuId;
      state.lakara = hit.lakara;
      state.selectedSlot = `${hit.purusha}:${hit.vacana}`;
      setStudioMode('conjugate');
      renderRootList();
      renderHeader();
      renderDerivation();
      renderMatrix();
    };

    const openBtn = document.createElement('button');
    openBtn.type = 'button';
    openBtn.className = 'trace-open-btn';
    openBtn.textContent = 'Open in Matrix →';
    openBtn.addEventListener('click', (ev) => {
      ev.stopPropagation();
      openInMatrix();
    });

    card.tabIndex = 0;
    card.setAttribute('role', 'button');
    card.addEventListener('click', openInMatrix);
    card.addEventListener('keydown', (ev) => {
      if (ev.key === 'Enter' || ev.key === ' ') {
        ev.preventDefault();
        openInMatrix();
      }
    });

    foot.append(reasons, openBtn);
    card.append(top, meaning, metaRow, foot);
    outEl.appendChild(card);
  });
}

async function init() {
  const res = await fetch('./dhatus.json');
  state.data = await res.json();
  tracer = new ReverseDhatuTracer(state.data);

  renderGanaFilter();
  renderRootList();
  renderHeader();
  renderDerivation();
  renderMatrix();
  renderTraceResults();

  document.getElementById('modeConjugateBtn')?.addEventListener('click', () => setStudioMode('conjugate'));
  document.getElementById('modeTraceBtn')?.addEventListener('click', () => setStudioMode('trace'));
  document.getElementById('traceFormInput')?.addEventListener('input', renderTraceResults);
  document.getElementById('traceContextInput')?.addEventListener('input', renderTraceResults);

  for (const chip of document.querySelectorAll('.trace-example-btn')) {
    chip.addEventListener('click', () => {
      const f = document.getElementById('traceFormInput');
      const c = document.getElementById('traceContextInput');
      if (f) f.value = chip.dataset.form || '';
      if (c) c.value = chip.dataset.ctx || '';
      renderTraceResults();
    });
  }

  els.rootSearch.addEventListener('input', (e) => {
    state.searchQuery = e.target.value;
    renderRootList();
  });

  els.chantBtn.addEventListener('click', chantFullParadigm);
  els.practiceBtn.addEventListener('click', togglePractice);

  for (const btn of document.querySelectorAll('.engine-btn')) {
    btn.addEventListener('click', () => {
      stopChant();
      const mode = btn.dataset.engine;
      audio.setEngine(mode);
      for (const b of document.querySelectorAll('.engine-btn')) {
        b.classList.toggle('active', b === btn);
      }
    });
  }

  for (const btn of document.querySelectorAll('.rate-btn')) {
    btn.addEventListener('click', () => {
      state.rate = Number(btn.dataset.rate) || 1.0;
      for (const b of document.querySelectorAll('.rate-btn')) {
        b.classList.toggle('active', b === btn);
      }
    });
  }

  window.addEventListener('keydown', (e) => {
    const tag = document.activeElement?.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA') return;
    if (!document.getElementById('traceWorkspace')?.hidden) return;
    if (e.code === 'Space') {
      e.preventDefault();
      chantFullParadigm();
    } else if (e.key >= '1' && e.key <= '9') {
      const idx = Number(e.key) - 1;
      const row = PURUSHAS[Math.floor(idx / 3)].key;
      const vac = VACANAS[idx % 3];
      handleCellClick(`${row}:${vac}`);
    } else if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
      const avail = LAKARA_ORDER.filter((lk) => currentDhatu().lakaras[lk]);
      const cur = avail.indexOf(state.lakara);
      const next = (cur + (e.key === 'ArrowRight' ? 1 : -1) + avail.length) % avail.length;
      selectLakara(avail[next]);
    } else if (e.key.toLowerCase() === 'p') {
      togglePractice();
    }
  });
}

init();
