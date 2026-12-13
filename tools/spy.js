// Spion: zählt, was die Seite an die Grafikkarte und an 2D-Flächen schickt, je Fläche und Sekunde. Mit __SPY_NOOP werden die Zeichenaufrufe
// nicht ausgeführt (die Software-Grafik des Prüfrechners würde sonst den Hauptfaden blockieren und das Bild verfälschen).
(() => {
  const S = window.__spy = { ctx: [], draws: {}, px: {}, compile: [], sync: [], put: {}, putpx: {}, workers: [], msgs: {}, t0: performance.now(), tex: {} };
  const NOOP = !!window.__SPY_NOOP, ids = new WeakMap(), sec = () => Math.floor((performance.now()) / 1000);
  const name = (cv) => (cv.id || cv.className || '') + '@' + ((cv.closest && cv.closest('section, header') || {}).id || '-');
  const gc = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function (type, ...a) {
    const c = gc.call(this, type, ...a);
    if (c && /webgl/.test(type) && !ids.has(c)) { ids.set(c, S.ctx.length); S.ctx.push({ t: Math.round(performance.now()), cv: this, stack: (new Error().stack || '').split('\n').slice(2, 4).map((l) => l.trim().replace(/^at /, '').replace(/\(?file:.*?index\.html/, '')).join(' < ') }); }
    if (c && type === '2d' && !c.__spy) { c.__spy = 1; }
    return c;
  };
  const P = WebGL2RenderingContext.prototype, vp = new WeakMap();
  const oV = P.viewport; P.viewport = function (x, y, w, h) { vp.set(this, w * h); return oV.call(this, x, y, w, h); };
  for (const fn of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced']) {
    const o = P[fn];
    P[fn] = function (...a) { const id = ids.get(this) ?? -1, k = id + ':' + sec(); S.draws[k] = (S.draws[k] || 0) + 1; S.px[k] = (S.px[k] || 0) + (vp.get(this) || 0); if (!NOOP) return o.apply(this, a); };
  }
  const oC = P.compileShader; P.compileShader = function (s) { S.compile.push([Math.round(performance.now()), ids.get(this) ?? -1, 'compile', (this.getShaderSource(s) || '').length]); return oC.call(this, s); };
  const oL = P.linkProgram; P.linkProgram = function (p) { S.compile.push([Math.round(performance.now()), ids.get(this) ?? -1, 'link', 0]); return oL.call(this, p); };
  const oG = P.getProgramParameter; P.getProgramParameter = function (p, what) { const t = performance.now(), r = oG.call(this, p, what), d = performance.now() - t; if (what === this.LINK_STATUS || d > 2) S.sync.push([Math.round(t), ids.get(this) ?? -1, what === this.LINK_STATUS ? 'LINK_STATUS' : what === 0x91B1 ? 'COMPLETION' : 'param', Math.round(d * 10) / 10]); return r; };
  for (const fn of ['readPixels', 'finish', 'getError', 'texImage2D', 'texSubImage2D', 'texImage3D', 'texStorage2D', 'texStorage3D']) {
    const o = P[fn]; P[fn] = function (...a) { const t = performance.now(), r = o.apply(this, a), d = performance.now() - t; const k = (ids.get(this) ?? -1) + ':' + fn; const e = S.tex[k] || (S.tex[k] = [0, 0]); e[0]++; e[1] += d; return r; };
  }
  const C = CanvasRenderingContext2D.prototype, oP = C.putImageData;
  C.putImageData = function (img, ...a) { const k = name(this.canvas) + ':' + sec(); S.put[k] = (S.put[k] || 0) + 1; S.putpx[k] = (S.putpx[k] || 0) + img.width * img.height; return oP.call(this, img, ...a); };
  const W = window.Worker; window.Worker = function (url, opt) { const w = new W(url, opt), id = S.workers.length; S.workers.push(Math.round(performance.now())); w.addEventListener('message', () => { const k = id + ':' + sec(); S.msgs[k] = (S.msgs[k] || 0) + 1; }); return w; }; window.Worker.prototype = W.prototype;
  window.__spyDump = () => ({ ctx: S.ctx.map((c) => ({ t: c.t, name: name(c.cv), size: c.cv.width + '×' + c.cv.height, inDoc: document.contains(c.cv), stack: c.stack })), draws: S.draws, px: S.px, compile: S.compile, sync: S.sync, put: S.put, putpx: S.putpx, workers: S.workers, msgs: S.msgs, tex: S.tex });
})();
