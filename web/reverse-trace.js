/**
 * Reverse Dhātu Tracer (Tiṅanta → Dhātu) for Dhātu-rūpāṇi Web Studio.
 * Mirrors Python `dhaturupa.trace(form, context)` with Devanagari/IAST support,
 * upasarga peeling, exact O(1) index, Pāṇinian morphological fallback, and
 * semantic context disambiguation.
 */

const UPASARGAS = [
  ['prati', 'प्रति', 'back, toward, against, in return'],
  ['abhi', 'अभि', 'toward, facing, intensely'],
  ['adhi', 'अधि', 'over, above, upon, governing'],
  ['pari', 'परि', 'around, completely, fully'],
  ['parā', 'परा', 'away, back, defeat'],
  ['anu', 'अनु', 'after, along, following, experiencing'],
  ['apa', 'अप', 'away, off, down'],
  ['ava', 'अव', 'down, off, away'],
  ['ati', 'अति', 'beyond, exceedingly, past'],
  ['api', 'अपि', 'upon, near, also'],
  ['upa', 'उप', 'near, toward, approaching, under'],
  ['sam', 'सम्', 'together, completely, well'],
  ['nis', 'निस्', 'out, away, without'],
  ['nir', 'निर्', 'out, away, without'],
  ['dus', 'दुस्', 'badly, difficult'],
  ['dur', 'दुर्', 'badly, difficult'],
  ['pra', 'प्र', 'forth, forward, onward, very'],
  ['ud', 'उद्', 'up, upward, out'],
  ['ut', 'उत्', 'up, upward, out'],
  ['vi', 'वि', 'apart, distinctly, away, without'],
  ['ni', 'नि', 'down, into, within'],
  ['su', 'सु', 'well, good, easily'],
  ['ā', 'आ', 'toward, hither, back, near'],
];

const UPASARGA_SHIFTS = {
  'anu:bhū': 'to experience, feel, perceive, undergo',
  'sam:bhū': 'to arise, occur, be possible, happen',
  'pra:bhū': 'to prevail, arise, be capable, rule',
  'ā:gam': 'to come, arrive, return',
  'upa:gam': 'to approach, go near, attain',
  'prati:gam': 'to return, go back',
  'ni:gam': 'to enter, arrive at, conclude',
  'vi:jñā': 'to discern, distinguish, understand clearly',
  'pra:jñā': 'to know well, recognize, perceive',
  'anu:jñā': 'to permit, consent, allow',
  'ā:dā': 'to take, receive, accept, seize',
  'pra:dā': 'to bestow, grant, give away',
  'upa:diś': 'to teach, instruct, advise',
  'pra:viś': 'to enter, go into',
  'ud:sthā': 'to rise, stand up, arise',
  'upa:sthā': 'to stand near, attend, worship',
  'pra:sthā': 'to set out, depart',
  'vi:smṛ': 'to forget',
  'ā:nī': 'to bring, fetch',
  'apa:nī': 'to lead away, remove',
  'sam:kṛ': 'to refine, consecrate, prepare',
  'upa:kṛ': 'to help, benefit, assist',
  'apa:kṛ': 'to harm, injure, wrong',
  'prati:kṛ': 'to counteract, retaliate, requite',
  'pra:paś': 'to behold, see clearly',
  'ā:ruh': 'to ascend, climb, mount',
  'ava:ruh': 'to descend, climb down',
};

const LAKARA_CUES = {
  'laṭ': new Set(['now', 'today', 'present', 'currently', 'always', 'every', 'daily', 'is', 'are', 'am', 'does', 'adhunā', 'adya', 'sadā']),
  'laṅ': new Set(['yesterday', 'past', 'ago', 'was', 'were', 'did', 'once', 'before', 'earlier', 'hyaḥ', 'purā', 'abhavat', 'āsīt']),
  'liṭ': new Set(['perfect', 'once', 'long', 'ago', 'remote', 'past', 'became', 'happened', 'did', 'made', 'spoke', 'said', 'went', 'purā', 'babhūva', 'cakāra', 'āsa']),
  'lṛṭ': new Set(['tomorrow', 'will', 'shall', 'future', 'soon', 'later', 'next', 'śvaḥ', 'bhaviṣyati']),
  'loṭ': new Set(['please', 'command', 'order', 'imperative', 'let', 'must', 'go', 'come', 'do', 'bhavatu', 'kuru', 'gaccha']),
  'vidhiliṅ': new Set(['should', 'would', 'may', 'might', 'could', 'ought', 'wish', 'if', 'optative', 'potential', 'yadi', 'cet', 'syāt']),
};

const PERIPHRASTIC_AUX_TABLES = [
  ['bhū', ['ām', 'āṃ'], 'parasmaipada', [
    ['babhūva', 'babhūvatuḥ', 'babhūvuḥ'],
    ['babhūvitha', 'babhūvathuḥ', 'babhūva'],
    ['babhūva', 'babhūviva', 'babhūvima'],
  ]],
  ['kṛ', ['āñ', 'āṃ', 'ām', 'ān'], 'parasmaipada', [
    ['cakāra', 'cakratuḥ', 'cakruḥ'],
    ['cakartha', 'cakrathuḥ', 'cakra'],
    ['cakāra', 'cakṛva', 'cakṛma'],
  ]],
  ['kṛ', ['āñ', 'āṃ', 'ām', 'ān'], 'ātmanepada', [
    ['cakre', 'cakrāte', 'cakrire'],
    ['cakṛṣe', 'cakrāthe', 'cakṛḍhve'],
    ['cakre', 'cakṛvahe', 'cakṛmahe'],
  ]],
  ['as', ['ām'], 'parasmaipada', [
    ['āsa', 'āsatuḥ', 'āsuḥ'],
    ['āsitha', 'āsathuḥ', 'āsa'],
    ['āsa', 'āsiva', 'āsima'],
  ]],
];

const PERIPHRASTIC_AUX_SUFFIXES = (() => {
  const purushas = ['prathama', 'madhyama', 'uttama'];
  const vacanas = ['ekavacana', 'dvivacana', 'bahuvacana'];
  const out = [];
  for (const [auxRoot, conns, pada, grid] of PERIPHRASTIC_AUX_TABLES) {
    for (let pi = 0; pi < 3; pi++) {
      for (let vi = 0; vi < 3; vi++) {
        for (const conn of conns) {
          out.push([conn + grid[pi][vi], auxRoot, pada, purushas[pi], vacanas[vi]]);
        }
      }
    }
  }
  out.sort((a, b) => b[0].length - a[0].length);
  return out;
})();

const FALLBACK_SUFFIXES = [
  ['anti', 'laṭ', 'prathama', 'bahuvacana'],
  ['ante', 'laṭ', 'prathama', 'bahuvacana'],
  ['syati', 'lṛṭ', 'prathama', 'ekavacana'],
  ['ṣyati', 'lṛṭ', 'prathama', 'ekavacana'],
  ['antu', 'loṭ', 'prathama', 'bahuvacana'],
  ['eyuḥ', 'vidhiliṅ', 'prathama', 'bahuvacana'],
  ['etām', 'vidhiliṅ', 'prathama', 'dvivacana'],
  ['eyam', 'vidhiliṅ', 'uttama', 'ekavacana'],
  ['atām', 'laṅ', 'prathama', 'dvivacana'],
  ['āmi', 'laṭ', 'uttama', 'ekavacana'],
  ['āvaḥ', 'laṭ', 'uttama', 'dvivacana'],
  ['āmaḥ', 'laṭ', 'uttama', 'bahuvacana'],
  ['āni', 'loṭ', 'uttama', 'ekavacana'],
  ['ati', 'laṭ', 'prathama', 'ekavacana'],
  ['ataḥ', 'laṭ', 'prathama', 'dvivacana'],
  ['asi', 'laṭ', 'madhyama', 'ekavacana'],
  ['athaḥ', 'laṭ', 'madhyama', 'dvivacana'],
  ['atha', 'laṭ', 'madhyama', 'bahuvacana'],
  ['ate', 'laṭ', 'prathama', 'ekavacana'],
  ['atu', 'loṭ', 'prathama', 'ekavacana'],
  ['et', 'vidhiliṅ', 'prathama', 'ekavacana'],
  ['ti', 'laṭ', 'prathama', 'ekavacana'],
  ['te', 'laṭ', 'prathama', 'ekavacana'],
  ['si', 'laṭ', 'madhyama', 'ekavacana'],
  ['mi', 'laṭ', 'uttama', 'ekavacana'],
  ['tu', 'loṭ', 'prathama', 'ekavacana'],
  ['at', 'laṅ', 'prathama', 'ekavacana'],
  ['an', 'laṅ', 'prathama', 'bahuvacana'],
  ['am', 'laṅ', 'uttama', 'ekavacana'],
];

const DEV_CONS = {
  'क': 'k', 'ख': 'kh', 'ग': 'g', 'घ': 'gh', 'ङ': 'ṅ',
  'च': 'c', 'छ': 'ch', 'ज': 'j', 'झ': 'jh', 'ञ': 'ñ',
  'ट': 'ṭ', 'ठ': 'ṭh', 'ड': 'ḍ', 'ढ': 'ḍh', 'ण': 'ṇ',
  'त': 't', 'थ': 'th', 'द': 'd', 'ध': 'dh', 'न': 'n',
  'प': 'p', 'फ': 'ph', 'ब': 'b', 'भ': 'bh', 'म': 'm',
  'य': 'y', 'र': 'r', 'ल': 'l', 'व': 'v',
  'श': 'ś', 'ष': 'ṣ', 'स': 's', 'ह': 'h',
};

const DEV_VOWELS = {
  'अ': 'a', 'आ': 'ā', 'इ': 'i', 'ई': 'ī', 'उ': 'u', 'ऊ': 'ū',
  'ऋ': 'ṛ', 'ॠ': 'ṝ', 'ऌ': 'ḷ', 'ए': 'e', 'ऐ': 'ai', 'ओ': 'o', 'औ': 'au',
};

const DEV_MATRAS = {
  'ा': 'ā', 'ि': 'i', 'ी': 'ī', 'ु': 'u', 'ू': 'ū',
  'ृ': 'ṛ', 'ॄ': 'ṝ', 'ॢ': 'ḷ', 'े': 'e', 'ै': 'ai', 'ो': 'o', 'ौ': 'au',
};

const STOPWORDS = new Set([
  'to', 'a', 'an', 'the', 'of', 'in', 'on', 'at', 'for', 'by', 'with',
  'from', 'and', 'or', 'be', 'is', 'are', 'am', 'he', 'she', 'it', 'they',
  'we', 'you', 'i', 'one', 'oneself', 'someone', 'something',
]);

export function devanagariToIast(text) {
  const chars = Array.from(text || '');
  let out = '';
  for (let i = 0; i < chars.length; i++) {
    const c = chars[i];
    const next = chars[i + 1];
    if (DEV_CONS[c]) {
      out += DEV_CONS[c];
      if (next === '्') {
        i++;
      } else if (DEV_MATRAS[next]) {
        out += DEV_MATRAS[next];
        i++;
      } else {
        out += 'a';
      }
    } else if (DEV_VOWELS[c]) {
      out += DEV_VOWELS[c];
    } else if (c === 'ं' || c === 'ँ') {
      out += 'ṃ';
    } else if (c === 'ः') {
      out += 'ḥ';
    } else {
      out += c;
    }
  }
  return out;
}

function normalizeForm(text) {
  let s = (text || '').trim();
  if (!s) return '';
  if (/[\u0900-\u097F]/.test(s)) s = devanagariToIast(s);
  return s.replace(/[।॥,.\?!;:'"()\[\]]+/g, '').trim().toLowerCase().replace(/ṁ/g, 'ṃ');
}

function tokenizeSemantics(text) {
  if (!text) return new Set();
  let raw = text;
  if (/[\u0900-\u097F]/.test(raw)) raw = `${raw} ${devanagariToIast(raw)}`;
  const tokens = new Set();
  const matches = raw.toLowerCase().match(/[a-zāīūṛṝḷḹēōṃḥṅñṭḍṇśṣ]+/g) || [];
  for (const w of matches) {
    if (w.length <= 1 || STOPWORDS.has(w)) continue;
    tokens.add(w);
    for (const suf of ['ing', 'ies', 'es', 'ed', 's']) {
      if (w.length > suf.length + 2 && w.endsWith(suf)) {
        const stem = w.slice(0, -suf.length) + (suf === 'ies' ? 'y' : '');
        tokens.add(stem);
        if ((suf === 'ing' || suf === 'ed') && !stem.endsWith('e')) tokens.add(`${stem}e`);
        break;
      }
    }
  }
  return tokens;
}

function levenshtein(a, b) {
  if (a === b) return 0;
  if (!a) return b.length;
  if (!b) return a.length;
  let prev = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) {
    const curr = [i];
    for (let j = 1; j <= b.length; j++) {
      const cost = a[i - 1] === b[j - 1] ? 0 : 1;
      curr.push(Math.min(curr[j - 1] + 1, prev[j] + 1, prev[j - 1] + cost));
    }
    prev = curr;
  }
  return prev[b.length];
}

function peelUpasargas(iastForm) {
  const splits = [[null, null, '', iastForm]];
  const seen = new Set([`:${iastForm}`]);
  const add = (u, ud, us, rem) => {
    const k = `${u || ''}:${rem}`;
    if (!seen.has(k) && rem.length >= 3) {
      seen.add(k);
      splits.push([u, ud, us, rem]);
    }
  };
  for (const [u, ud, us] of UPASARGAS) {
    if (iastForm.startsWith(u) && iastForm.length - u.length >= 3) {
      add(u, ud, us, iastForm.slice(u.length));
    }
    if (u.endsWith('a') && iastForm.startsWith(`${u.slice(0, -1)}ā`)) {
      add(u, ud, us, `a${iastForm.slice(u.length)}`);
    }
    // yaṇ-sandhi for i-final upasargas: ni+a->nya, vi+a->vya, adhi+a->adhya, prati+a->pratya, abhi+a->abhya, pari+a->parya, ati+a->atya, api+a->apya
    if (u.endsWith('i')) {
      const yp = `${u.slice(0, -1)}y`;
      if (iastForm.startsWith(yp) && iastForm.length - yp.length >= 3) {
        const rem = iastForm.slice(yp.length);
        if ('aāuūṛeo'.includes(rem[0])) add(u, ud, us, rem);
      }
    }
    // yaṇ-sandhi for u-final upasargas: anu+a->anva, su+a->sva
    if (u.endsWith('u')) {
      const vp = `${u.slice(0, -1)}v`;
      if (iastForm.startsWith(vp) && iastForm.length - vp.length >= 3) {
        const rem = iastForm.slice(vp.length);
        if ('aāiīṛeo'.includes(rem[0])) add(u, ud, us, rem);
      }
    }
  }
  return splits;
}

export class ReverseDhatuTracer {
  constructor(data) {
    this.data = data;
    this.index = new Map();
    this.stems = [];
    this.byRoot = new Map();
    this._buildIndex();
  }

  _buildIndex() {
    for (const d of this.data.dhatus || []) {
      const latStem = d.lakaras?.['laṭ']?.stemIast || d.iast;
      const stemEntry = {
        dhatuId: d.id,
        dhatu: d.iast,
        dhatuDeva: d.deva,
        gana: d.gana,
        ganaName: d.ganaName,
        ganaDeva: d.ganaDeva,
        pada: d.pada,
        meaning: d.meaning,
        stem: latStem.toLowerCase(),
      };
      this.stems.push(stemEntry);
      if (!this.byRoot.has(d.iast)) this.byRoot.set(d.iast, stemEntry);

      for (const [lakara, lObj] of Object.entries(d.lakaras || {})) {
        for (const [purusha, vMap] of Object.entries(lObj.forms || {})) {
          for (const [vacana, f] of Object.entries(vMap || {})) {
            const key = normalizeForm(f.iast);
            if (!key) continue;
            const entry = {
              dhatuId: d.id,
              dhatu: d.iast,
              dhatuDeva: d.deva,
              gana: d.gana,
              ganaName: d.ganaName,
              ganaDeva: d.ganaDeva,
              pada: lObj.pada || d.pada,
              meaning: d.meaning,
              lakara,
              purusha,
              vacana,
              formIast: f.iast,
              formDeva: f.deva,
              baseDeva: f.baseDeva || f.deva,
              suffixDeva: f.suffixDeva || '',
            };
            if (!this.index.has(key)) this.index.set(key, []);
            this.index.get(key).push(entry);
          }
        }
      }
    }
  }

  _reverseCausativeCandidates(base) {
    const results = [];
    const seen = new Set();
    const add = (root, isCausative) => {
      const entry = this.byRoot.get(root);
      if (entry && !seen.has(root)) {
        seen.add(root);
        results.push([entry, isCausative]);
      }
    };

    // 1. Exact Gaṇa 10 stem match (e.g. coray + a = coraya → cur)
    const stemWithA = `${base}a`;
    for (const st of this.stems) {
      if (st.gana === 10 && st.stem === stemWithA) add(st.dhatu, false);
    }

    // 2. Direct root match (e.g. āsāñcakre → ās)
    add(base, false);

    // 3. Causative (ṇic) or Gaṇa 10 '-ay-' stripping + vṛddhi/guṇa reversal
    if (base.endsWith('ay') && base.length >= 4) {
      const core = base.slice(0, -2);
      const coreEntry = this.byRoot.get(core);
      if (coreEntry) add(core, coreEntry.gana !== 10);

      if (core.endsWith('āp') && core.length >= 3) {
        add(core.slice(0, -1), true);
      }

      const replacements = [
        ['āv', 'ū'], ['āv', 'u'],
        ['āy', 'ī'], ['āy', 'i'],
        ['ār', 'ṛ'], ['ar', 'ṛ'],
        ['ā', 'a'],
        ['o', 'u'], ['o', 'ū'],
        ['e', 'i'], ['e', 'ī'],
        ['ai', 'i'], ['au', 'u'],
      ];
      for (const [src, dst] of replacements) {
        const idx = core.indexOf(src);
        if (idx !== -1) {
          const cand = core.slice(0, idx) + dst + core.slice(idx + src.length);
          const candEntry = this.byRoot.get(cand);
          if (candEntry) add(cand, candEntry.gana !== 10);
        }
      }
    }

    return results;
  }

  _periphrasticLitLookup(rem, form, upaIast, upaDeva, upaSense) {
    const out = [];
    for (const [suf, auxRoot, pada, purusha, vacana] of PERIPHRASTIC_AUX_SUFFIXES) {
      if (!rem.endsWith(suf) || rem.length <= suf.length + 1) continue;
      const base = rem.slice(0, -suf.length);
      const matched = this._reverseCausativeCandidates(base);
      if (matched.length === 0) continue;

      for (const [st, isCausative] of matched) {
        const shifted = upaIast ? UPASARGA_SHIFTS[`${upaIast}:${st.dhatu}`] || null : null;
        const morphScore = !upaIast ? 0.98 : (shifted ? 0.97 : 0.93);
        out.push({
          ...st,
          pada,
          lakara: 'liṭ',
          purusha,
          vacana,
          formIast: rem,
          formDeva: form,
          baseDeva: st.dhatuDeva,
          suffixDeva: suf,
          auxiliary: auxRoot,
          isCausative,
          upasarga: upaIast,
          upasargaDeva: upaDeva,
          upasargaSense: upaSense,
          effectiveMeaning: shifted || st.meaning,
          idiomaticShift: Boolean(shifted),
          matchType: 'periphrastic_lit',
          morphScore,
        });
      }
      if (out.length > 0) break;
    }
    return out;
  }

  _passiveYakLookup(rem, form, upaIast, upaDeva, upaSense) {
    const yakSuffixes = [
      ['yāmahe', 'laṭ', 'uttama', 'bahuvacana'], ['yāvahe', 'laṭ', 'uttama', 'dvivacana'],
      ['yāmahi', 'laṅ', 'uttama', 'bahuvacana'], ['yāvahi', 'laṅ', 'uttama', 'dvivacana'],
      ['yantām', 'loṭ', 'prathama', 'bahuvacana'], ['yadhvam', 'laṅ', 'madhyama', 'bahuvacana'],
      ['yadhve', 'laṭ', 'madhyama', 'bahuvacana'], ['yante', 'laṭ', 'prathama', 'bahuvacana'],
      ['yanta', 'laṅ', 'prathama', 'bahuvacana'], ['yatām', 'loṭ', 'prathama', 'ekavacana'],
      ['yetām', 'laṅ', 'prathama', 'dvivacana'], ['yathāḥ', 'laṅ', 'madhyama', 'ekavacana'],
      ['yethām', 'laṅ', 'madhyama', 'dvivacana'], ['yethe', 'laṭ', 'madhyama', 'dvivacana'],
      ['yeran', 'vidhiliṅ', 'prathama', 'bahuvacana'], ['yate', 'laṭ', 'prathama', 'ekavacana'],
      ['yete', 'laṭ', 'prathama', 'dvivacana'], ['yase', 'laṭ', 'madhyama', 'ekavacana'],
      ['yata', 'laṅ', 'prathama', 'ekavacana'], ['yeta', 'vidhiliṅ', 'prathama', 'ekavacana'],
      ['ye', 'laṭ', 'uttama', 'ekavacana'],
    ];
    const yakMap = {
      'hū': ['hu', 'hve'], 'śrū': ['śru'], 'bhū': ['bhū'], 'stū': ['stu'],
      'jī': ['ji'], 'nī': ['nī'], 'bhī': ['bhī'], 'krī': ['krī'],
      'dī': ['dā'], 'dhī': ['dhā'], 'sthī': ['sthā'], 'pī': ['pā'], 'hī': ['hā'], 'mī': ['mā'],
      'kri': ['kṛ'], 'hri': ['hṛ'], 'smri': ['smṛ'], 'stīr': ['stṝ', 'stṛ'],
      'uc': ['vac'], 'gṛh': ['grah'], 'badh': ['bandh'], 'jñā': ['jñā'],
    };
    const out = [];
    for (const [suf, lakara, purusha, vacana] of yakSuffixes) {
      if (!rem.endsWith(suf) || rem.length <= suf.length + 1) continue;
      let stem = rem.slice(0, -suf.length);
      if (lakara === 'laṅ') {
        if (!stem.startsWith('a') || stem.length < 3) continue;
        stem = stem.slice(1);
      }
      const matched = [];
      const seenR = new Set();
      const addR = (r) => {
        const entry = this.byRoot.get(r);
        if (entry && !seenR.has(r)) { seenR.add(r); matched.push(entry); }
      };
      for (const r of (yakMap[stem] || [])) addR(r);
      addR(stem);
      if (matched.length === 0 && stem.length >= 2) {
        if (stem.endsWith('ū')) addR(`${stem.slice(0, -1)}u`);
        else if (stem.endsWith('ī')) addR(`${stem.slice(0, -1)}i`);
        else if (stem.endsWith('ri')) addR(`${stem.slice(0, -2)}ṛ`);
      }
      if (matched.length === 0) continue;
      matched.forEach((st, idx) => {
        const shifted = upaIast ? UPASARGA_SHIFTS[`${upaIast}:${st.dhatu}`] || null : null;
        const canonBonus = (idx === 0 && Object.prototype.hasOwnProperty.call(yakMap, stem)) ? 0.015 : 0;
        const morphScore = (!upaIast ? 0.97 : (shifted ? 0.96 : 0.93)) + canonBonus;
        out.push({
          ...st, pada: 'ātmanepada', voice: 'karmaṇi', lakara, purusha, vacana,
          formIast: rem, formDeva: form, baseDeva: st.dhatuDeva, suffixDeva: suf,
          upasarga: upaIast, upasargaDeva: upaDeva, upasargaSense: upaSense,
          effectiveMeaning: shifted || st.meaning, idiomaticShift: Boolean(shifted),
          matchType: 'passive_yak', morphScore,
        });
      });
      if (out.length > 0) break;
    }
    return out;
  }

  _reverseGradationRoots(core) {
    const out = [];
    const seen = new Set();
    const add = (r) => {
      const entry = this.byRoot.get(r);
      if (entry && !seen.has(r)) { seen.add(r); out.push(entry); }
    };
    add(core);
    if (core.endsWith('āy') && core.length >= 3) add(core.slice(0, -1));
    const reps = [
      ['ār', 'ṛ'], ['ār', 'ṝ'], ['ar', 'ṛ'],
      ['āv', 'ū'], ['āv', 'u'], ['āy', 'ī'], ['āy', 'i'],
      ['au', 'u'], ['au', 'ū'], ['ai', 'i'], ['ai', 'ī'],
      ['o', 'u'], ['o', 'ū'], ['e', 'i'], ['e', 'ī'], ['ā', 'a'],
    ];
    for (const [src, dst] of reps) {
      const idx = core.indexOf(src);
      if (idx !== -1) add(core.slice(0, idx) + dst + core.slice(idx + src.length));
    }
    return out;
  }

  _aoristLunLookup(rem, form, upaIast, upaDeva, upaSense) {
    const canonical = {
      'abhūt': ['bhū', 'parasmaipada', 'prathama', 'ekavacana'],
      'abhūvan': ['bhū', 'parasmaipada', 'prathama', 'bahuvacana'],
      'adāt': ['dā', 'parasmaipada', 'prathama', 'ekavacana'],
      'adhāt': ['dhā', 'parasmaipada', 'prathama', 'ekavacana'],
      'asthāt': ['sthā', 'parasmaipada', 'prathama', 'ekavacana'],
      'apāt': ['pā', 'parasmaipada', 'prathama', 'ekavacana'],
      'agāt': ['gam', 'parasmaipada', 'prathama', 'ekavacana'],
      'agamat': ['gam', 'parasmaipada', 'prathama', 'ekavacana'],
      'avocat': ['vac', 'parasmaipada', 'prathama', 'ekavacana'],
      'adrākṣīt': ['dṛś', 'parasmaipada', 'prathama', 'ekavacana'],
      'alabdha': ['labh', 'ātmanepada', 'prathama', 'ekavacana'],
      'akārṣīt': ['kṛ', 'parasmaipada', 'prathama', 'ekavacana'],
      'anaiṣīt': ['nī', 'parasmaipada', 'prathama', 'ekavacana'],
      'aśrauṣīt': ['śru', 'parasmaipada', 'prathama', 'ekavacana'],
      'ajaiṣīt': ['ji', 'parasmaipada', 'prathama', 'ekavacana'],
      'ajeṣṭa': ['ji', 'ātmanepada', 'prathama', 'ekavacana'],
      'ajeṣṭi': ['ji', 'ātmanepada', 'prathama', 'ekavacana'],
      'arautsīt': ['rudh', 'parasmaipada', 'prathama', 'ekavacana'],
      'abhaitsīt': ['bhid', 'parasmaipada', 'prathama', 'ekavacana'],
      'acchaitsīt': ['chid', 'parasmaipada', 'prathama', 'ekavacana'],
    };
    const out = [];
    const emit = (st, pada, purusha, vacana, subkind, voice = 'kartari') => {
      const shifted = upaIast ? UPASARGA_SHIFTS[`${upaIast}:${st.dhatu}`] || null : null;
      const morphScore = !upaIast ? 0.97 : (shifted ? 0.96 : 0.93);
      out.push({
        ...st, pada, voice, lakara: 'luṅ', purusha, vacana,
        formIast: rem, formDeva: form, baseDeva: st.dhatuDeva, suffixDeva: subkind,
        aoristKind: subkind, upasarga: upaIast, upasargaDeva: upaDeva, upasargaSense: upaSense,
        effectiveMeaning: shifted || st.meaning, idiomaticShift: Boolean(shifted),
        matchType: 'aorist_lun', morphScore,
      });
    };

    if (canonical[rem]) {
      const [root, pada, purusha, vacana] = canonical[rem];
      const st = this.byRoot.get(root);
      if (st) { emit(st, pada, purusha, vacana, 'aorist'); return out; }
    }
    if ((!rem.startsWith('a') && !rem.startsWith('ā')) || rem.length < 4) return out;
    const unaug = rem.slice(1);

    // ciṇ passive aorist (a- + vṛddhi/guṇa + -i): abodhi -> budh, astāri -> stṛ/stṝ
    if (rem.startsWith('a') && unaug.endsWith('i') && unaug.length >= 3) {
      const core = unaug.slice(0, -1);
      for (const st of this._reverseGradationRoots(core)) {
        emit(st, 'ātmanepada', 'prathama', 'ekavacana', 'ciṇ passive aorist', 'karmaṇi');
      }
      if (out.length > 0) return out;
    }

    const sigSufs = [
      ['iṣīt', 'parasmaipada', 'prathama', 'ekavacana'], ['iṣṭa', 'ātmanepada', 'prathama', 'ekavacana'],
      ['ṣīt', 'parasmaipada', 'prathama', 'ekavacana'], ['sīt', 'parasmaipada', 'prathama', 'ekavacana'],
      ['ṣṭa', 'ātmanepada', 'prathama', 'ekavacana'], ['ṣṭi', 'ātmanepada', 'prathama', 'ekavacana'],
      ['sta', 'ātmanepada', 'prathama', 'ekavacana'], ['īt', 'parasmaipada', 'prathama', 'ekavacana'],
    ];
    for (const [suf, pada, purusha, vacana] of sigSufs) {
      if (!unaug.endsWith(suf) || unaug.length <= suf.length) continue;
      const core = unaug.slice(0, -suf.length);
      for (const st of this._reverseGradationRoots(core)) {
        emit(st, pada, purusha, vacana, 'sigmatic aorist');
      }
      if (out.length > 0) return out;
    }
    return out;
  }

  _futureSetLutLookup(rem, form, upaIast, upaDeva, upaSense) {
    const sufs = [
      ['iṣyāmahe', 'lṛṭ', 'ātmanepada', 'uttama', 'bahuvacana'],
      ['iṣyāvahe', 'lṛṭ', 'ātmanepada', 'uttama', 'dvivacana'],
      ['iṣyante', 'lṛṭ', 'ātmanepada', 'prathama', 'bahuvacana'],
      ['iṣyanti', 'lṛṭ', 'parasmaipada', 'prathama', 'bahuvacana'],
      ['iṣyate', 'lṛṭ', 'ātmanepada', 'prathama', 'ekavacana'],
      ['iṣyati', 'lṛṭ', 'parasmaipada', 'prathama', 'ekavacana'],
      ['iṣyasi', 'lṛṭ', 'parasmaipada', 'madhyama', 'ekavacana'],
      ['iṣyase', 'lṛṭ', 'ātmanepada', 'madhyama', 'ekavacana'],
      ['iṣyāmi', 'lṛṭ', 'parasmaipada', 'uttama', 'ekavacana'],
      ['iṣye', 'lṛṭ', 'ātmanepada', 'uttama', 'ekavacana'],
      ['itāsmi', 'luṭ', 'parasmaipada', 'uttama', 'ekavacana'],
      ['itāraḥ', 'luṭ', 'parasmaipada', 'prathama', 'bahuvacana'],
      ['itāsi', 'luṭ', 'parasmaipada', 'madhyama', 'ekavacana'],
      ['itāse', 'luṭ', 'ātmanepada', 'madhyama', 'ekavacana'],
      ['itā', 'luṭ', 'parasmaipada', 'prathama', 'ekavacana'],
      ['ṭāsi', 'luṭ', 'parasmaipada', 'madhyama', 'ekavacana'],
      ['ṭāse', 'luṭ', 'ātmanepada', 'madhyama', 'ekavacana'],
      ['ṭā', 'luṭ', 'parasmaipada', 'prathama', 'ekavacana'],
    ];
    const irreg = {
      'draṣ': 'dṛś', 'sraṣ': 'sṛj', 'yaṣ': 'yaj', 'bhet': 'bhid',
      'chet': 'chid', 'rot': 'rudh', 'gan': 'gam', 'kar': 'kṛ',
    };
    const out = [];
    for (const [suf, lakara, pada, purusha, vacana] of sufs) {
      if (!rem.endsWith(suf) || rem.length <= suf.length + 1) continue;
      const core = rem.slice(0, -suf.length);
      const matched = [];
      if (irreg[core] && this.byRoot.get(irreg[core])) matched.push(this.byRoot.get(irreg[core]));
      for (const st of this._reverseGradationRoots(core)) {
        if (!matched.includes(st)) matched.push(st);
      }
      if (matched.length === 0) continue;
      for (const st of matched) {
        const shifted = upaIast ? UPASARGA_SHIFTS[`${upaIast}:${st.dhatu}`] || null : null;
        const morphScore = (!upaIast ? 0.97 : (shifted ? 0.96 : 0.93)) + (st.dhatu === core ? 0.015 : 0);
        out.push({
          ...st, pada, lakara, purusha, vacana,
          formIast: rem, formDeva: form, baseDeva: st.dhatuDeva, suffixDeva: suf,
          upasarga: upaIast, upasargaDeva: upaDeva, upasargaSense: upaSense,
          effectiveMeaning: shifted || st.meaning, idiomaticShift: Boolean(shifted),
          matchType: 'future_set_lut', morphScore,
        });
      }
      if (out.length > 0) break;
    }
    return out;
  }

  trace(form, context = '', topK = 5) {
    const norm = normalizeForm(form);
    if (!norm) return [];

    const splits = peelUpasargas(norm);
    const ctxTokens = tokenizeSemantics(context);
    const raw = [];
    const seen = new Set();

    // 1. Exact index lookup (bare + upasarga-peeled)
    for (const [upaIast, upaDeva, upaSense, rem] of splits) {
      const hits = this.index.get(rem) || [];
      for (const h of hits) {
        const dk = `${h.dhatuId}|${upaIast || ''}|${h.lakara}|${h.purusha}|${h.vacana}`;
        if (seen.has(dk)) continue;
        seen.add(dk);
        const shiftKey = upaIast ? `${upaIast}:${h.dhatu}` : '';
        const shifted = UPASARGA_SHIFTS[shiftKey] || null;
        const morphScore = !upaIast ? 1.0 : (shifted ? 0.99 : 0.94);
        raw.push({
          ...h,
          upasarga: upaIast,
          upasargaDeva: upaDeva,
          upasargaSense: upaSense,
          effectiveMeaning: shifted || h.meaning,
          idiomaticShift: Boolean(shifted),
          matchType: upaIast ? 'exact_upasarga' : 'exact',
          morphScore,
        });
      }
    }

    // 1b. Periphrastic perfect (ām-liṭ: -āmbabhūva, -āñcakāra, -āmāsa) with optional ṇic causative
    if (raw.length === 0) {
      for (const [upaIast, upaDeva, upaSense, rem] of splits) {
        const hits = this._periphrasticLitLookup(rem, form, upaIast, upaDeva, upaSense);
        for (const h of hits) {
          const dk = `${h.dhatuId}|${upaIast || ''}|${h.lakara}|${h.purusha}|${h.vacana}`;
          if (seen.has(dk)) continue;
          seen.add(dk);
          raw.push(h);
        }
      }
    }

    // 1c. Karmaṇi passive (yak: -yate, -yata, -yatām, -yeta — e.g. hūyate -> hu, kriyate -> kṛ)
    if (raw.length === 0) {
      for (const [upaIast, upaDeva, upaSense, rem] of splits) {
        const hits = this._passiveYakLookup(rem, form, upaIast, upaDeva, upaSense);
        for (const h of hits) {
          const dk = `${h.dhatuId}|${upaIast || ''}|${h.lakara}|${h.purusha}|${h.vacana}`;
          if (seen.has(dk)) continue;
          seen.add(dk);
          raw.push(h);
        }
      }
    }

    // 1d. Aorist (luṅ: ciṇ passive aorist, sigmatic s/iṣ-aorist, canonical root/a-aorists)
    if (raw.length === 0) {
      for (const [upaIast, upaDeva, upaSense, rem] of splits) {
        const hits = this._aoristLunLookup(rem, form, upaIast, upaDeva, upaSense);
        for (const h of hits) {
          const dk = `${h.dhatuId}|${upaIast || ''}|${h.lakara}|${h.purusha}|${h.vacana}`;
          if (seen.has(dk)) continue;
          seen.add(dk);
          raw.push(h);
        }
      }
    }

    // 1e. Seṭ lṛṭ (-iṣyati/-iṣye) & luṭ periphrastic future (-itāse/-ṭāsi)
    if (raw.length === 0) {
      for (const [upaIast, upaDeva, upaSense, rem] of splits) {
        const hits = this._futureSetLutLookup(rem, form, upaIast, upaDeva, upaSense);
        for (const h of hits) {
          const dk = `${h.dhatuId}|${upaIast || ''}|${h.lakara}|${h.purusha}|${h.vacana}`;
          if (seen.has(dk)) continue;
          seen.add(dk);
          raw.push(h);
        }
      }
    }

    // 2. Pāṇinian suffix/stem fallback if no exact hit
    if (raw.length === 0) {
      for (const [upaIast, upaDeva, upaSense, rem] of splits) {
        for (const [suf, lakara, purusha, vacana] of FALLBACK_SUFFIXES) {
          if (!rem.endsWith(suf) || rem.length <= suf.length + 1) continue;
          let rawStem = rem.slice(0, -suf.length);
          if (lakara === 'laṅ' && rawStem.startsWith('a') && rawStem.length >= 3) rawStem = rawStem.slice(1);
          const bare = rawStem.endsWith('a') && rawStem.length >= 3 ? rawStem.slice(0, -1) : rawStem;
          for (const st of this.stems) {
            const catBare = st.stem.endsWith('a') && st.stem.length >= 3 ? st.stem.slice(0, -1) : st.stem;
            const dist = Math.min(
              levenshtein(rawStem, st.stem),
              levenshtein(bare, catBare),
              levenshtein(bare, st.dhatu.toLowerCase()),
            );
            const sim = 1 - dist / Math.max(rawStem.length, st.stem.length, 1);
            if (sim < 0.62) continue;
            const dk = `${st.dhatuId}|${upaIast || ''}|${lakara}|${purusha}|${vacana}`;
            if (seen.has(dk)) continue;
            seen.add(dk);
            const shifted = upaIast ? UPASARGA_SHIFTS[`${upaIast}:${st.dhatu}`] || null : null;
            raw.push({
              ...st,
              lakara,
              purusha,
              vacana,
              formIast: rem,
              formDeva: form,
              baseDeva: st.dhatuDeva,
              suffixDeva: suf,
              upasarga: upaIast,
              upasargaDeva: upaDeva,
              upasargaSense: upaSense,
              effectiveMeaning: shifted || st.meaning,
              idiomaticShift: Boolean(shifted),
              matchType: 'morphological_fallback',
              morphScore: Number((0.45 + sim * 0.35).toFixed(3)),
            });
          }
          if (raw.length > 0) break;
        }
      }
    }

    if (raw.length === 0) return [];

    // 3. Semantic context reranking
    const scored = raw.map((c) => {
      let semBoost = 0;
      const reasons = [
        c.matchType === 'exact_upasarga'
          ? `Exact match (${c.upasarga} + √${c.dhatu})`
          : c.matchType === 'exact'
            ? 'Exact conjugation match'
            : c.matchType === 'periphrastic_lit'
              ? `Periphrastic perfect (${c.isCausative ? 'ṇic + ' : ''}ām + √${c.auxiliary || 'bhū'} liṭ)`
              : c.matchType === 'passive_yak'
                ? `Karmaṇi passive (yak: √${c.dhatu} + ya)`
                : c.matchType === 'aorist_lun'
                  ? `Pāṇinian luṅ (${c.aoristKind || 'aorist'})`
                  : c.matchType === 'future_set_lut'
                    ? `Pāṇinian ${c.lakara} (seṭ/luṭ future)`
                    : 'Pāṇinian stem/suffix match',
      ];

      if (ctxTokens.size > 0) {
        const mTokens = tokenizeSemantics(`${c.effectiveMeaning} ${c.upasargaSense || ''}`);
        const overlap = [...ctxTokens].filter((t) => mTokens.has(t));
        if (overlap.length > 0) {
          const sim = overlap.length / Math.max(1, Math.sqrt(mTokens.size * Math.min(ctxTokens.size, 8)));
          semBoost += Math.min(1.8, sim * 2.4);
          reasons.push(`Semantic match (${overlap.slice(0, 3).join(', ')})`);
          if (c.idiomaticShift) {
            semBoost += 0.65;
            reasons.push(`Idiomatic ${c.upasarga}+√${c.dhatu} sense`);
          }
        }
        const cues = LAKARA_CUES[c.lakara];
        if (cues) {
          const cueHits = [...ctxTokens].filter((t) => cues.has(t));
          if (cueHits.length > 0) {
            semBoost += 0.45;
            reasons.push(`${c.lakara} cue (${cueHits.slice(0, 2).join(', ')})`);
          }
        }
        if (c.lakara === 'loṭ' && context.includes('!')) {
          semBoost += 0.35;
          reasons.push('Imperative punctuation');
        }
      }

      const logit = c.morphScore * 3.2 + semBoost * 2.2;
      return { ...c, semanticScore: Number(semBoost.toFixed(3)), reasons, _logit: logit };
    });

    scored.sort((a, b) => b._logit - a._logit || b.morphScore - a.morphScore || a.dhatu.localeCompare(b.dhatu));
    const top = scored.slice(0, topK);
    const maxL = Math.max(...top.map((c) => c._logit));
    const exps = top.map((c) => Math.exp(c._logit - maxL));
    const sumExp = exps.reduce((a, b) => a + b, 0) || 1;

    return top.map((c, idx) => {
      const prob = Number((exps[idx] / sumExp).toFixed(4));
      const tierScale = c.matchType.startsWith('exact')
        ? 0.98
        : (['periphrastic_lit', 'passive_yak', 'aorist_lun', 'future_set_lut'].includes(c.matchType) ? 0.96 : 0.78);
      const conf = Number(Math.min(0.99, prob * tierScale).toFixed(3));
      const { _logit, ...clean } = c;
      return { ...clean, probability: prob, confidence: conf };
    });
  }
}
