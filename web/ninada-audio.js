// On-Device Sanskrit Neural TTS Engine (Ninada + Vāgdhenu Web ONNX)
// Serializes ONNX inference calls (preventing concurrent session crashes)
// and unlocks AudioContext synchronously on user gesture for reliable playback.

const ORT_CDN_BASE = 'https://cdn.jsdelivr.net/npm/onnxruntime-web@1.21.0/dist/';
let ortPromise = null;

async function ensureBrowserOrt() {
  if (globalThis.ort?.InferenceSession) {
    if (globalThis.ort.env?.wasm && !globalThis.ort.env.wasm.wasmPaths) {
      globalThis.ort.env.wasm.wasmPaths = ORT_CDN_BASE;
    }
    return globalThis.ort;
  }
  if (!ortPromise) {
    ortPromise = (async () => {
      const mod = await import(`${ORT_CDN_BASE}ort.webgpu.min.mjs`);
      const ort = mod?.default?.InferenceSession ? mod.default : mod;
      if (!ort?.InferenceSession) throw new Error('Failed to load onnxruntime-web');
      if (ort.env?.wasm) {
        ort.env.wasm.wasmPaths = ORT_CDN_BASE;
        ort.env.wasm.simd = true;
        const hc = navigator.hardwareConcurrency || 4;
        ort.env.wasm.numThreads = window.crossOriginIsolated ? Math.min(4, hc) : 1;
      }
      globalThis.ort = ort;
      return ort;
    })().catch((err) => {
      ortPromise = null;
      throw err;
    });
  }
  return ortPromise;
}

export class NinadaChantEngine {
  constructor() {
    this.ctx = null;
    this.analyser = null;
    this.engine = 'ninada'; // 'ninada' | 'vagdhenu'
    this.ninadaPromise = null;
    this.vagdhenuEngine = null;
    this.bufferCache = new Map();
    this.pendingSynth = new Map();
    this.synthQueue = Promise.resolve();
    this.activeSource = null;
    this.playbackToken = 0;
    this.ninadaReady = false;
    this.vagdhenuReady = false;
    this.statusListeners = new Set();
  }

  onStatus(fn) {
    this.statusListeners.add(fn);
    return () => this.statusListeners.delete(fn);
  }

  emit(state) {
    for (const fn of this.statusListeners) fn(state);
  }

  setEngine(mode) {
    if (mode !== 'ninada' && mode !== 'vagdhenu') return;
    this.getContext();
    this.stop();
    this.engine = mode;
    const isReady = mode === 'ninada' ? this.ninadaReady : this.vagdhenuReady;
    const label = mode === 'ninada' ? 'Ninada' : 'Vāgdhenu';
    this.emit({
      phase: isReady ? 'ready' : 'idle',
      activeId: null,
      message: isReady ? `${label} ready (on-device)` : `${label} ready on click`,
    });
  }

  getContext() {
    if (!this.ctx) {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      this.ctx = new Ctx();
      this.analyser = this.ctx.createAnalyser();
      this.analyser.fftSize = 64;
      this.analyser.smoothingTimeConstant = 0.78;
      this.analyser.connect(this.ctx.destination);
    }
    if (this.ctx.state === 'suspended') {
      this.ctx.resume().catch(() => {});
    }
    return this.ctx;
  }

  getFrequencyData() {
    if (!this.analyser) return null;
    const data = new Uint8Array(this.analyser.frequencyBinCount);
    this.analyser.getByteFrequencyData(data);
    return data;
  }

  enqueueOnnx(fn) {
    const run = this.synthQueue.then(fn, fn);
    this.synthQueue = run.then(() => undefined, () => undefined);
    return run;
  }

  async loadNinada() {
    if (this.ninadaPromise) return this.ninadaPromise;
    this.emit({ phase: 'loading', message: 'Loading Ninada Sanskrit voice...' });
    this.ninadaPromise = (async () => {
      const ort = await ensureBrowserOrt();
      const mod = await import('./tts/ninada/ninada.mjs');
      const factory = mod.default || mod.ninada;
      const instance = await factory('sa', {
        hub: true,
        ort,
        onProgress: (p) => {
          if (p?.message) {
            this.emit({ phase: 'loading', message: p.message });
          } else if (p?.total) {
            const pct = Math.min(99, Math.round(((p.loaded || 0) / p.total) * 100));
            this.emit({ phase: 'loading', message: `Loading Ninada ONNX (${pct}%)...` });
          }
        },
      });
      this.ninadaReady = true;
      return instance;
    })().catch((err) => {
      this.ninadaPromise = null;
      this.emit({ phase: 'error', message: `Ninada unavailable: ${err.message}` });
      throw err;
    });
    return this.ninadaPromise;
  }

  async loadVagdhenu() {
    if (this.vagdhenuEngine) return this.vagdhenuEngine;
    this.emit({ phase: 'loading', message: 'Loading Vāgdhenu chant engine...' });
    await ensureBrowserOrt();
    const mod = await import('./tts/vagdhenu/vagdhenu-onnx.js');
    const EngineCtor = mod.VagdhenuWebEngine;
    this.vagdhenuEngine = new EngineCtor();
    return this.vagdhenuEngine;
  }

  async synthesizeBuffer(devanagariText, engineMode = this.engine) {
    const clean = devanagariText.trim();
    const cacheKey = `${engineMode}::${clean}`;
    if (this.bufferCache.has(cacheKey)) return this.bufferCache.get(cacheKey);
    if (this.pendingSynth.has(cacheKey)) return this.pendingSynth.get(cacheKey);

    const task = this.enqueueOnnx(async () => {
      if (this.bufferCache.has(cacheKey)) return this.bufferCache.get(cacheKey);
      let pcm, sr;
      if (engineMode === 'vagdhenu') {
        const eng = await this.loadVagdhenu();
        const res = await eng.synthesizeInBrowser(
          clean,
          { meter: 'auto', nfe: 5 },
          (info) => {
            if (info?.message) {
              this.emit({ phase: 'loading', message: info.message });
            }
          }
        );
        this.vagdhenuReady = true;
        pcm = res?.audio;
        sr = res?.sampleRate || 24000;
        // Silence guard: Vāgdhenu is a metrical verse model and can gate ultra-short 1-word inputs to silence.
        if (pcm && pcm.length) {
          let sumSq = 0;
          for (let i = 0; i < pcm.length; i++) sumSq += pcm[i] * pcm[i];
          const rms = Math.sqrt(sumSq / pcm.length);
          const durSec = pcm.length / sr;
          if (durSec < 0.25 || rms < 0.012) {
            this.emit({ phase: 'loading', message: 'Short form — using Ninada voice...' });
            const ninada = await this.loadNinada();
            const fb = await ninada.synthesize(clean.replace(/[।॥]/g, ' ').trim(), { lang: 'sa' });
            pcm = fb.audio || fb.pcm;
            sr = fb.sampleRate || fb.sampling_rate || 24000;
          }
        }
      } else {
        const ninada = await this.loadNinada();
        const res = await ninada.synthesize(clean, { lang: 'sa' });
        pcm = res.audio || res.pcm;
        sr = res.sampleRate || res.sampling_rate || 24000;
      }
      if (!pcm || !pcm.length) throw new Error(`Empty audio from ${engineMode}`);
      const ctx = this.getContext();
      const buf = ctx.createBuffer(1, pcm.length, sr);
      buf.copyToChannel(pcm instanceof Float32Array ? pcm : new Float32Array(pcm), 0);
      this.bufferCache.set(cacheKey, buf);
      return buf;
    })
      .finally(() => {
        this.pendingSynth.delete(cacheKey);
      })
      .catch((err) => {
        this.emit({ phase: 'error', message: `${engineMode} error: ${err.message}` });
        throw err;
      });

    this.pendingSynth.set(cacheKey, task);
    return task;
  }

  prefetch(devanagariText) {
    const isReady = this.engine === 'ninada' ? this.ninadaReady : this.vagdhenuReady;
    if (!isReady) return;
    this.synthesizeBuffer(devanagariText, this.engine).catch(() => {});
  }

  stop() {
    this.playbackToken++;
    if (this.activeSource) {
      try {
        this.activeSource.onended = null;
        this.activeSource.stop();
        this.activeSource.disconnect();
      } catch {
        // already stopped
      }
      this.activeSource = null;
    }
    const isReady = this.engine === 'ninada' ? this.ninadaReady : this.vagdhenuReady;
    this.emit({ phase: isReady ? 'ready' : 'idle', activeId: null });
  }

  async speak(devanagariText, { id = null, rate = 1.0 } = {}) {
    // Unlock AudioContext synchronously inside the user gesture BEFORE any await
    const ctx = this.getContext();
    this.stop();
    const token = this.playbackToken;
    const mode = this.engine;
    const label = mode === 'ninada' ? 'Ninada' : 'Vāgdhenu';
    const isReady = mode === 'ninada' ? this.ninadaReady : this.vagdhenuReady;
    this.emit({
      phase: 'synthesizing',
      activeId: id,
      message: isReady ? `Synthesizing (${label})...` : `Loading ${label} (on-device)...`,
    });

    const buffer = await this.synthesizeBuffer(devanagariText, mode);
    if (token !== this.playbackToken) return false;

    if (ctx.state === 'suspended') {
      try {
        await ctx.resume();
      } catch {
        // ignore
      }
    }

    return new Promise((resolve) => {
      const src = ctx.createBufferSource();
      src.buffer = buffer;
      src.playbackRate.value = rate;
      src.connect(this.analyser);
      this.activeSource = src;

      this.emit({ phase: 'playing', activeId: id, message: `Chanting via ${label}` });

      src.onended = () => {
        if (this.activeSource === src) {
          this.activeSource = null;
        }
        if (token === this.playbackToken) {
          this.emit({ phase: 'ready', activeId: null, message: `${label} ready (on-device)` });
          resolve(true);
        } else {
          resolve(false);
        }
      };
      src.start(0);
    });
  }
}
