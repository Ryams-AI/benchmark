/* ==========================================================================
   BENCHMARK — one-page app
   Vanilla JS. No dependencies, no build step.
   ========================================================================== */

(() => {
  'use strict';

  if (!window.BENCHMARK_DATA) {
    document.body.insertAdjacentHTML(
      'beforeend',
      '<div class="noscript">Data file data.js did not load. Run <code>python scripts/build_data.py</code> and reload.</div>'
    );
    return;
  }

  // These bindings are re-assigned in place by applyLiveData() when a newer
  // data hash is discovered, so the page can hot-swap without reloading.
  let DATA;
  let meta;
  let providers;
  let categories;
  let models;
  let PROVIDER_IDS;
  let CATEGORY_BY_ID;
  let MODEL_BY_ID;
  let LB_CATEGORIES;

  function setData(nextData) {
    DATA = nextData;
    ({ meta, providers, categories, models } = nextData);
    PROVIDER_IDS = Object.keys(providers);
    CATEGORY_BY_ID = Object.fromEntries(categories.map((c) => [c.id, c]));
    MODEL_BY_ID = new Map(models.map((m) => [m.id, m]));
    LB_CATEGORIES = categories.filter((c) => c.id !== 'overall');
    window.BENCHMARK_DATA = nextData;
  }

  setData(window.BENCHMARK_DATA);

  const REDUCED_MOTION = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const LIVE_POLL_MS = 30000;

  const state = {
    category: 'overall',
    modelFilter: 'all', // all | open | proprietary
    activeProviders: new Set(PROVIDER_IDS),
    selected: null,
    mediaMode: 'image', // image | video
    mediaSelected: null,
    dirQuery: '',
    dirFilter: 'all', // all | llm | media | open
    lastFocus: null,
    checkingLive: false,
    advisor: {
      lang: null,
      step: 'describe', // describe | refine | result
      text: '',
      analysis: null,
      confirmedNeed: null,
      priority: null, // value | quality | budget | open
      volume: 'unknown', // '0' | '1' | '2' | 'unknown'
      error: null,
    },
  };

  const $ = (id) => document.getElementById(id);
  const els = {};

  /* ======================================================================
     Formatting helpers
     ====================================================================== */

  const HTML_ESCAPES = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
  const esc = (value) => String(value ?? '').replace(/[&<>"']/g, (ch) => HTML_ESCAPES[ch]);
  const fmt1 = new Intl.NumberFormat('en-US', { minimumFractionDigits: 1, maximumFractionDigits: 1 });

  function formatScore(value) {
    if (value == null || !Number.isFinite(value)) return '—';
    return fmt1.format(value);
  }

  function formatCostShort(value) {
    if (value == null || !Number.isFinite(value)) return '—';
    const a = Math.abs(value);
    if (a >= 100) return '$' + Math.round(value).toLocaleString('en-US');
    if (a >= 0.01) return '$' + value.toFixed(2);
    return '$' + value.toFixed(4);
  }

  function formatCostPrecise(value) {
    if (value == null || !Number.isFinite(value)) return '—';
    const a = Math.abs(value);
    if (a >= 100) return '$' + value.toFixed(2).replace(/\.00$/, '');
    if (a >= 1) return '$' + value.toFixed(2);
    if (a >= 0.01) return '$' + value.toFixed(3);
    if (a >= 0.0001) return '$' + value.toFixed(4);
    return '$' + value.toFixed(6);
  }

  function formatCostTick(value) {
    if (value >= 100) return '$' + Math.round(value).toLocaleString('en-US');
    return '$' + value.toLocaleString('en-US', { maximumSignificantDigits: 2, maximumFractionDigits: 6 });
  }

  function formatListPrice(value) {
    if (value == null || !Number.isFinite(value)) return 'Varies';
    return Number.isInteger(value) ? '$' + value : '$' + value.toFixed(2);
  }

  function formatMediaPackPrice(model) {
    const m = model.media;
    return '$' + m.cost.toFixed(2) + ' / ' + (m.costUnit === '1k images' ? '1k images' : 'min');
  }

  function mediaCostNoun(model) {
    return model.kind === 'image' ? '1k images' : 'min of video';
  }

  function mediaUnitPriceText(model) {
    const m = model.media;
    if (model.kind === 'image') return '$' + m.unitCost.toFixed(3).replace(/0$/, '') + ' / image';
    return formatCostShort(m.cost / 60) + ' / second';
  }

  function formatDateUTC(iso) {
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return String(iso || '');
    return new Intl.DateTimeFormat('en-US', { month: 'short', day: 'numeric', year: 'numeric', timeZone: 'UTC' }).format(d);
  }

  function formatTimeUTC(iso) {
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return '';
    return new Intl.DateTimeFormat('en-GB', { hour: '2-digit', minute: '2-digit', hour12: false, timeZone: 'UTC' }).format(d) + ' UTC';
  }

  function formatRelease(release) {
    const s = String(release || '');
    if (!/^\d{8}$/.test(s)) return s;
    const d = new Date(Date.UTC(Number(s.slice(0, 4)), Number(s.slice(4, 6)) - 1, Number(s.slice(6, 8))));
    return new Intl.DateTimeFormat('en-US', { month: 'short', day: 'numeric', year: 'numeric', timeZone: 'UTC' }).format(d);
  }

  function formatVerified(date) {
    const s = String(date || '');
    const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s);
    if (!m) return s;
    const d = new Date(Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3])));
    return new Intl.DateTimeFormat('en-US', { month: 'short', day: 'numeric', year: 'numeric', timeZone: 'UTC' }).format(d);
  }

  function normalizeSearch(value) {
    return String(value || '')
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .toLowerCase()
      .replace(/\s+/g, ' ')
      .trim();
  }

  function f1(value) {
    return (Math.round(value * 10) / 10).toString();
  }

  /* ======================================================================
     Small math / chart helpers
     ====================================================================== */

  function computeFrontier(points) {
    const sorted = [...points].sort((a, b) => a.x - b.x || b.y - a.y);
    const frontier = [];
    let best = -Infinity;
    for (const p of sorted) {
      if (p.y > best + 1e-9) {
        frontier.push(p);
        best = p.y;
      }
    }
    return frontier;
  }

  function niceValue(v) {
    if (!(v > 0)) return v;
    const exp = Math.floor(Math.log10(v));
    const base = v / Math.pow(10, exp);
    let n;
    if (base < 1.2) n = 1;
    else if (base < 1.75) n = 1.5;
    else if (base < 2.25) n = 2;
    else if (base < 2.75) n = 2.5;
    else if (base < 3.5) n = 3;
    else if (base < 4.5) n = 4;
    else if (base < 5.5) n = 5;
    else if (base < 6.5) n = 6;
    else if (base < 8) n = 7.5;
    else n = 8;
    return n * Math.pow(10, exp);
  }

  // Log-scale domain with 1-2-5 ticks, plus smart filling for narrow ranges.
  function logDomain(minV, maxV, maxTicks = 9) {
    if (!(minV > 0) || !(maxV > 0)) return { min: 1, max: 10, ticks: [1, 2, 5, 10] };
    if (maxV <= minV * 1.001) {
      minV = minV / 1.6;
      maxV = maxV * 1.6;
    }
    const lo = minV / 1.35;
    const hi = maxV * 1.35;
    const e0 = Math.floor(Math.log10(lo)) - 1;
    const e1 = Math.ceil(Math.log10(hi)) + 1;
    let ticks = [];
    for (let e = e0; e <= e1; e++) {
      for (const mult of [1, 2, 5]) {
        const v = mult * Math.pow(10, e);
        if (v > lo && v < hi) ticks.push(v);
      }
    }
    ticks = [...new Set(ticks.map((v) => Number(v.toPrecision(12))))].sort((a, b) => a - b);

    if (ticks.length < 4) {
      const extra = [];
      if (!ticks.length || lo * 1.02 < ticks[0]) extra.push(niceValue(lo * 1.16));
      for (let i = 0; i < ticks.length - 1; i++) extra.push(niceValue(Math.sqrt(ticks[i] * ticks[i + 1])));
      if (ticks.length && ticks[ticks.length - 1] < hi * 0.98) extra.push(niceValue(hi * 0.86));
      ticks = Array.from(new Set([...ticks, ...extra].map((v) => Number(v.toPrecision(12)))))
        .sort((a, b) => a - b)
        .filter((v) => v > lo && v < hi);
    }

    while (ticks.length > maxTicks && maxTicks >= 2) {
      // Evenly sample the tick list while always keeping both ends.
      const last = ticks.length - 1;
      const idxs = [];
      for (let i = 0; i < maxTicks; i++) idxs.push(Math.round((i * last) / (maxTicks - 1)));
      const next = [...new Set(idxs)].map((i) => ticks[i]);
      if (next.length >= ticks.length || next.length < 2) break;
      ticks = next;
    }
    return { min: lo, max: hi, ticks };
  }

  function linearDomain(minV, maxV, maxTicks = 6, clampMax = Infinity) {
    let span = maxV - minV;
    if (!(span > 0)) span = Math.max(1, Math.abs(maxV) * 0.05);
    const pad = Math.max(span * 0.06, maxV > 200 ? 8 : 2);
    let lo = Math.max(0, minV - pad);
    let hi = maxV + pad;
    if (Number.isFinite(clampMax)) hi = Math.min(clampMax, hi);
    const intervals = Math.max(2, maxTicks - 1);
    const rawStep = (hi - lo) / intervals;
    const pow = Math.pow(10, Math.floor(Math.log10(rawStep)));
    const candidates = [1, 2, 2.5, 5, 10].map((m) => m * pow);
    const step = candidates.find((s) => (hi - lo) / s <= intervals + 1e-9) || 10 * pow;
    lo = Math.floor((lo + 1e-9) / step) * step;
    hi = Math.ceil((hi - 1e-9) / step) * step;
    if (Number.isFinite(clampMax)) hi = Math.min(hi, clampMax);
    const ticks = [];
    for (let v = lo; v <= hi + step * 1e-6; v += step) ticks.push(Number(v.toFixed(6)));
    return { min: lo, max: hi, ticks };
  }

  function findKnee(frontier) {
    if (!frontier.length) return null;
    const front = [...frontier].sort((a, b) => a.x - b.x);
    if (front.length === 1) return front[0];
    if (front.length === 2) {
      const ratioA = front[0].y / front[0].x;
      const ratioB = front[1].y / front[1].x;
      return ratioA >= ratioB ? front[0] : front[1];
    }
    const first = front[0];
    const last = front[front.length - 1];
    const x0 = Math.log10(first.x);
    const x1 = Math.log10(last.x);
    const y0 = first.y;
    const y1 = last.y;
    let best = front[0];
    let bestD = -Infinity;
    for (const p of front) {
      const tx = (Math.log10(p.x) - x0) / ((x1 - x0) || 1);
      const ty = (p.y - y0) / ((y1 - y0) || 1);
      const d = ty - tx;
      if (d > bestD) {
        bestD = d;
        best = p;
      }
    }
    return best;
  }

  function barWidth(value, min, max) {
    if (!(min > 0) || !(max > 0)) return 80;
    if (!(max > min)) return 82;
    const t = (Math.log(value) - Math.log(min)) / (Math.log(max) - Math.log(min));
    return Math.round(8 + 92 * Math.max(0, Math.min(1, t)));
  }

  /* ======================================================================
     Reusable scatter renderer
     ====================================================================== */

  function buildScatterSvg(opts) {
    const {
      key,
      points,
      frontier,
      selectedId,
      width,
      height,
      compact,
      xLabel,
      yLabel,
      xTickFormatter,
      yTickFormatter,
      yClampMax = Infinity,
      showKillZone = true,
      ariaLabel = '',
      xMaxTicks = null,
    } = opts;

    if (!points.length) return null;

    const selected = points.find((p) => p.id === selectedId) || null;
    const frontierIds = new Set(frontier.map((p) => p.id));
    const xs = points.map((p) => p.x);
    const ys = points.map((p) => p.y);
    const xd = logDomain(Math.min(...xs), Math.max(...xs), xMaxTicks || (compact ? 5 : 9));
    const yd = linearDomain(Math.min(...ys), Math.max(...ys), compact ? 5 : 6, yClampMax);

    const m = { left: compact ? 56 : 58, right: compact ? 12 : 18, top: 16, bottom: compact ? 48 : 54 };
    const pw = Math.max(100, width - m.left - m.right);
    const ph = Math.max(150, height - m.top - m.bottom);
    const pr = m.left + pw;
    const pb = m.top + ph;
    const x = (v) => m.left + ((Math.log(v) - Math.log(xd.min)) / (Math.log(xd.max) - Math.log(xd.min))) * pw;
    const y = (v) => m.top + (1 - (v - yd.min) / (yd.max - yd.min)) * ph;

    const dominated = selected
      ? points.filter((p) => p.id !== selected.id && p.x >= selected.x - 1e-9 && p.y <= selected.y + 1e-9)
      : [];

    const placed = [];
    const rectsOverlap = (a, b, gap = 3) =>
      a.x < b.x + b.w + gap && a.x + a.w + gap > b.x && a.y < b.y + b.h + gap && a.y + a.h + gap > b.y;
    const rectHitsDot = (rect, p, gap = 6) => {
      const px = x(p.x);
      const py = y(p.y);
      const nx = Math.max(rect.x, Math.min(px, rect.x + rect.w));
      const ny = Math.max(rect.y, Math.min(py, rect.y + rect.h));
      const dx = px - nx;
      const dy = py - ny;
      return dx * dx + dy * dy < gap * gap;
    };
    const insidePlot = (rect, pad = 2) => rect.x >= m.left + pad && rect.y >= m.top + pad && rect.x + rect.w <= pr - pad && rect.y + rect.h <= pb - pad;

    // ---- selected callout geometry (computed first so labels can avoid it)
    let callout = null;
    if (selected) {
      const sx = x(selected.x);
      const sy = y(selected.y);
      const title = selected.label;
      const sub = selected.calloutSub || '';
      const cw = Math.ceil(Math.max(title.length * 6.75 + 16, sub.length * 5.35 + 16, 132)) + 18;
      const ch = 46;
      const candidates = [
        { x: sx + 16, y: sy - 58 },
        { x: sx - cw - 16, y: sy - 58 },
        { x: sx + 16, y: sy + 14 },
        { x: sx - cw - 16, y: sy + 14 },
        { x: sx - cw / 2, y: sy - 72 },
        { x: sx - cw / 2, y: sy + 20 },
        { x: sx + 16, y: sy - 23 },
        { x: sx - cw - 16, y: sy - 23 },
      ];
      let chosen = null;
      for (const c of candidates) {
        const rect = { x: c.x, y: c.y, w: cw, h: ch };
        if (!insidePlot(rect, 4)) continue;
        if (placed.some((r) => rectsOverlap(rect, r, 3))) continue;
        if (points.some((p) => p.id !== selected.id && rectHitsDot(rect, p, 7))) continue;
        chosen = rect;
        break;
      }
      if (!chosen) {
        let fx = sx + 16;
        if (fx + cw > pr - 4) fx = sx - cw - 16;
        fx = Math.max(m.left + 4, Math.min(fx, pr - cw - 4));
        let fy = sy - ch - 10;
        if (fy < m.top + 4) fy = sy + 14;
        fy = Math.max(m.top + 4, Math.min(fy, pb - ch - 4));
        chosen = { x: fx, y: fy, w: cw, h: ch };
      }
      placed.push(chosen);
      callout = { rect: chosen, title, sub, color: selected.color };
    }

    // ---- frontier labels (desktop / tablet only; compact relies on tap)
    const labels = [];
    if (!compact) {
      const labelOrder = [...frontier]
        .filter((p) => p.id !== selectedId)
        .sort((a, b) => b.y - a.y || a.x - b.x);
      for (const p of labelOrder) {
        const text = p.label;
        const w = Math.ceil(text.length * 6.25) + 4;
        const h = 14;
        const px = x(p.x);
        const py = y(p.y);
        const candidates = [
          { dx: 10, dy: -20, anchor: 'start' },
          { dx: -10, dy: -20, anchor: 'end' },
          { dx: 10, dy: 8, anchor: 'start' },
          { dx: -10, dy: 8, anchor: 'end' },
          { dx: 0, dy: -29, anchor: 'middle' },
          { dx: 0, dy: 15, anchor: 'middle' },
          { dx: 12, dy: -8, anchor: 'start' },
          { dx: -12, dy: -8, anchor: 'end' },
        ];
        let placedLabel = null;
        for (const c of candidates) {
          let rx;
          if (c.anchor === 'start') rx = px + c.dx;
          else if (c.anchor === 'end') rx = px + c.dx - w;
          else rx = px + c.dx - w / 2;
          const rect = { x: rx, y: py + c.dy, w, h };
          if (!insidePlot(rect, 2)) continue;
          if (placed.some((r) => rectsOverlap(rect, r, 2))) continue;
          if (points.some((q) => q.id !== p.id && rectHitsDot(rect, q, 6))) continue;
          placedLabel = { rect, anchor: c.anchor, tx: c.anchor === 'start' ? rx : c.anchor === 'end' ? rx + w : rx + w / 2, ty: rect.y + 11, text };
          break;
        }
        if (placedLabel) {
          placed.push(placedLabel.rect);
          labels.push(placedLabel);
        }
      }
    }

    // ---- SVG assembly
    const parts = [];
    parts.push(
      `<svg class="scatter-svg${compact ? ' is-compact' : ''}" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="group" aria-label="${esc(ariaLabel)}" xmlns="http://www.w3.org/2000/svg">`
    );
    parts.push('<defs>');
    parts.push(
      `<pattern id="hatch-${key}" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="8" stroke="#CBD5E1" stroke-width="2.2" opacity=".75"/></pattern>`
    );
    parts.push(
      `<filter id="ds-${key}" x="-40%" y="-40%" width="180%" height="180%"><feDropShadow dx="0" dy="2" stdDeviation="2.5" flood-color="#0F172A" flood-opacity=".2"/></filter>`
    );
    parts.push(
      `<filter id="ts-${key}" x="-10%" y="-20%" width="120%" height="150%"><feDropShadow dx="0" dy="1" stdDeviation="1.6" flood-color="#0F172A" flood-opacity=".12"/></filter>`
    );
    parts.push('</defs>');

    // grid
    for (const t of xd.ticks) {
      parts.push(`<line class="grid-line vertical" x1="${f1(x(t))}" y1="${m.top}" x2="${f1(x(t))}" y2="${f1(pb)}"/>`);
    }
    for (const t of yd.ticks) {
      parts.push(`<line class="grid-line" x1="${m.left}" y1="${f1(y(t))}" x2="${f1(pr)}" y2="${f1(y(t))}"/>`);
    }

    // ticks
    for (const t of xd.ticks) {
      parts.push(`<text class="axis-label" x="${f1(x(t))}" y="${f1(pb + 18)}" text-anchor="middle">${esc(xTickFormatter(t))}</text>`);
    }
    for (const t of yd.ticks) {
      parts.push(`<text class="axis-label" x="${f1(m.left - 9)}" y="${f1(y(t) + 3.5)}" text-anchor="end">${esc(yTickFormatter(t))}</text>`);
    }

    // axis titles
    parts.push(`<text class="axis-title" x="${f1(m.left + pw / 2)}" y="${f1(height - 9)}" text-anchor="middle">${esc(xLabel)}</text>`);
    parts.push(
      `<text class="axis-title" x="11.5" y="${f1(m.top + ph / 2)}" text-anchor="middle" transform="rotate(-90 11.5 ${f1(m.top + ph / 2)})">${esc(yLabel)}</text>`
    );

    // kill zone
    if (selected && showKillZone) {
      const sx = Math.max(m.left, Math.min(pr, x(selected.x)));
      const sy = Math.max(m.top, Math.min(pb, y(selected.y)));
      const kw = pr - sx;
      const kh = pb - sy;
      if (kw > 0.5 && kh > 0.5) {
        parts.push(`<rect x="${f1(sx)}" y="${f1(sy)}" width="${f1(kw)}" height="${f1(kh)}" fill="#F1F4F8" opacity=".68"/>`);
        parts.push(`<rect x="${f1(sx)}" y="${f1(sy)}" width="${f1(kw)}" height="${f1(kh)}" fill="url(#hatch-${key})" opacity=".78"/>`);
        parts.push(
          `<line x1="${f1(sx)}" y1="${f1(sy)}" x2="${f1(pr)}" y2="${f1(sy)}" stroke="#64748B" stroke-width="1.1" stroke-dasharray="5 5" opacity=".6"/>`
        );
        parts.push(
          `<line x1="${f1(sx)}" y1="${f1(sy)}" x2="${f1(sx)}" y2="${f1(pb)}" stroke="#64748B" stroke-width="1.1" stroke-dasharray="5 5" opacity=".6"/>`
        );
        if (kw > 120 && kh > 36) {
          const killText = kw > 250 ? 'KILL ZONE · LOWER QUALITY, HIGHER COST' : 'KILL ZONE';
          parts.push(
            `<text class="kill-label" x="${f1(pr - 8)}" y="${f1(pb - 8)}" text-anchor="end" opacity=".82">${killText}</text>`
          );
        }
      }
    }

    // frontier line
    if (frontier.length >= 2) {
      const ordered = [...frontier].sort((a, b) => a.x - b.x);
      const pts = ordered.map((p) => `${f1(x(p.x))},${f1(y(p.y))}`).join(' ');
      parts.push(`<polyline class="frontier-line" points="${pts}"/>`);
    }

    // points: non-frontier first, then frontier, then selected on top
    const orderedPoints = [...points].sort((a, b) => {
      const rank = (p) => (p.id === selectedId ? 3 : frontierIds.has(p.id) ? 2 : 1);
      return rank(a) - rank(b);
    });
    for (const p of orderedPoints) {
      const isSel = selected && p.id === selected.id;
      const isFront = frontierIds.has(p.id);
      const r = isSel ? 7.6 : isFront ? 6.6 : 5.8;
      const px = f1(x(p.x));
      const py = f1(y(p.y));
      const aria = `${p.aria || p.label}. ${isSel ? 'Selected. Activate to clear its kill zone.' : 'Activate to pin its kill zone.'}`;
      let g = `<g class="pt${isSel ? ' is-selected' : ''}" data-id="${esc(p.id)}" transform="translate(${px} ${py})" tabindex="0" role="button" aria-pressed="${Boolean(isSel)}" aria-label="${esc(aria)}">`;
      if (isSel) {
        g += `<circle class="pt-ring" r="11.6" fill="#fff" stroke="${p.color}" stroke-width="2.2"/>`;
      }
      g += `<circle class="pt-focus" r="${f1(r + 5)}"/>`;
      g += `<circle class="pt-hit" r="16" fill="transparent"/>`;
      g += `<circle class="pt-dot" r="${r}" fill="${p.color}" stroke="rgba(15,23,42,.2)" stroke-width="1" filter="url(#ds-${key})"/>`;
      g += '</g>';
      parts.push(g);
    }

    // frontier labels
    for (const l of labels) {
      parts.push(`<text class="pt-label" x="${f1(l.tx)}" y="${f1(l.ty)}" text-anchor="${l.anchor}">${esc(l.text)}</text>`);
    }

    // selected callout
    if (callout) {
      const r = callout.rect;
      parts.push('<g class="callout" pointer-events="none">');
      parts.push(
        `<rect class="callout-bg" x="${f1(r.x)}" y="${f1(r.y)}" width="${f1(r.w)}" height="${f1(r.h)}" rx="9" fill="#FFFFFF" stroke="#E2E8F0" filter="url(#ts-${key})"/>`
      );
      parts.push(`<rect x="${f1(r.x)}" y="${f1(r.y)}" width="4" height="${f1(r.h)}" rx="2" fill="${callout.color}"/>`);
      parts.push(`<text class="callout-title" x="${f1(r.x + 15)}" y="${f1(r.y + 19)}">${esc(callout.title)}</text>`);
      parts.push(`<text class="callout-sub" x="${f1(r.x + 15)}" y="${f1(r.y + 35)}">${esc(callout.sub)}</text>`);
      parts.push('</g>');
    }

    parts.push('</svg>');
    return { svg: parts.join(''), dominatedCount: dominated.length };
  }

  /* ======================================================================
     Scatter interactions (hover tooltip + click / keyboard selection)
     ====================================================================== */

  const scatterCtx = {
    main: null,
    media: null,
  };

  function wireScatter(ctx) {
    const { host, wrap, tip } = ctx;
    let activeId = null;

    ctx.hideTip = () => {
      tip.classList.remove('is-visible', 'is-below');
      tip.setAttribute('aria-hidden', 'true');
      activeId = null;
    };

    const positionTip = (clientX, clientY) => {
      const wr = wrap.getBoundingClientRect();
      const tw = tip.offsetWidth;
      const th = tip.offsetHeight;
      const x = clientX - wr.left;
      const y = clientY - wr.top;
      const pad = 8;
      let left = Math.min(Math.max(x, tw / 2 + pad), wr.width - tw / 2 - pad);
      if (wr.width < tw + pad * 2) left = wr.width / 2;
      let top = y - 12;
      let below = false;
      if (top - th < 0) {
        top = y + 16;
        below = true;
      }
      tip.style.left = left + 'px';
      tip.style.top = top + 'px';
      tip.classList.toggle('is-below', below);
    };

    const showTipFor = (ptEl, clientX, clientY) => {
      const p = ctx.pointsById.get(ptEl.dataset.id);
      if (!p) return;
      activeId = p.id;
      tip.innerHTML = ctx.tipHtml(p);
      tip.classList.add('is-visible');
      tip.setAttribute('aria-hidden', 'false');
      positionTip(clientX, clientY);
    };

    host.addEventListener('mouseover', (event) => {
      const pt = event.target.closest ? event.target.closest('.pt') : null;
      if (!pt || !host.contains(pt)) return;
      if (pt.dataset.id === activeId && tip.classList.contains('is-visible')) return;
      showTipFor(pt, event.clientX, event.clientY);
    });

    host.addEventListener('mousemove', (event) => {
      if (!activeId) return;
      positionTip(event.clientX, event.clientY);
    });

    host.addEventListener('mouseout', (event) => {
      const pt = event.target.closest ? event.target.closest('.pt') : null;
      if (!pt) return;
      const to = event.relatedTarget && event.relatedTarget.closest ? event.relatedTarget.closest('.pt') : null;
      if (to === pt) return;
      ctx.hideTip();
    });

    host.addEventListener('click', (event) => {
      const pt = event.target.closest ? event.target.closest('.pt') : null;
      if (!pt) return;
      ctx.hideTip();
      ctx.onToggle(pt.dataset.id);
    });

    host.addEventListener('keydown', (event) => {
      if (event.key !== 'Enter' && event.key !== ' ') return;
      const pt = event.target.closest ? event.target.closest('.pt') : null;
      if (!pt) return;
      event.preventDefault();
      ctx.hideTip();
      ctx.onToggle(pt.dataset.id);
    });
  }

  /* ======================================================================
     Main insights view — LLM chart, cost ranking, picks
     ====================================================================== */

  function mainPointFor(model) {
    if (model.kind !== 'llm' || !model.livebench) return null;
    const lb = model.livebench;
    const score = lb.scores[state.category];
    const cost = lb.costs[state.category];
    if (score == null || !cost || cost.success == null) return null;
    const color = providers[model.provider].color;
    return {
      id: model.id,
      model,
      name: model.name,
      label: model.name,
      provider: model.provider,
      open: Boolean(model.open),
      color,
      score,
      cost: cost.success,
      taskCost: cost.task,
      x: cost.success,
      y: score,
      calloutSub: `${formatScore(score)} · ${formatCostShort(cost.success)} / successful task`,
      aria: `${model.name}: ${formatScore(score)} score, ${formatCostShort(cost.success)} per successful task`,
    };
  }

  function passesModelFilter(point) {
    if (state.modelFilter === 'open') return point.open;
    if (state.modelFilter === 'proprietary') return !point.open;
    return true;
  }

  function updateMainTexts() {
    const cat = CATEGORY_BY_ID[state.category];
    const isOverall = cat.id === 'overall';
    els.chartTitle.textContent = `Quality vs. cost · ${isOverall ? 'All domains' : cat.label}`;
    els.costTitle.textContent = `Cost, ranked · ${isOverall ? 'All domains' : cat.label}`;
    els.chartSub.innerHTML = isOverall
      ? 'Overall quality score vs. <b>estimated API cost per successful task</b> across all seven LiveBench 2.0 suites. The <b>value frontier</b> is the best quality at each price. Click a model to reveal its <b>kill zone</b> — everything that scores lower and costs more.'
      : `${esc(cat.description)} Score vs. <b>estimated API cost per successful task</b>. The <b>value frontier</b> is the best quality at each price. Click a model to reveal its <b>kill zone</b>.`;
    els.costSub.textContent = 'Cost per successful task. Cheapest first. Click a row to highlight a model.';
  }

  function renderMain() {
    const allPoints = models.map(mainPointFor).filter(Boolean);
    const visible = allPoints.filter((p) => state.activeProviders.has(p.provider) && passesModelFilter(p));

    if (state.selected && !visible.some((p) => p.id === state.selected)) {
      state.selected = null;
    }

    const frontier = computeFrontier(visible);

    updateMainTexts();
    drawMainChart(visible, frontier);
    renderCostRows(visible);
    renderHighlightSelect(visible);
    renderInsights(visible, frontier);
    updateMainMeta(allPoints, visible);
    syncMainControls();
  }

  function drawMainChart(visible, frontier) {
    const ctx = scatterCtx.main;
    const host = els.chartHost;
    if (ctx.hideTip) ctx.hideTip();
    const width = Math.max(280, Math.floor(host.clientWidth || 720));
    const compact = width < 520;
    const height = compact ? 362 : width < 660 ? 400 : 438;

    if (!visible.length) {
      host.innerHTML = `<div class="chart-empty" style="height:${height}px"><strong>No ranked LLMs match these filters</strong><span>Turn a lab back on, or switch the model filter to “All”.</span></div>`;
      ctx.pointsById = new Map();
      ctx.visible = [];
      return;
    }

    const cat = CATEGORY_BY_ID[state.category];
    const res = buildScatterSvg({
      key: 'main',
      points: visible,
      frontier,
      selectedId: state.selected,
      width,
      height,
      compact,
      xLabel: 'Cost per successful task (USD, log scale) →',
      yLabel: cat.id === 'overall' ? 'Quality score (0–100) →' : `${cat.short} score (0–100) →`,
      xTickFormatter: formatCostTick,
      yTickFormatter: (v) => (Number.isInteger(v) ? String(v) : String(Number(v.toFixed(1)))),
      yClampMax: 100,
      showKillZone: true,
      ariaLabel: `Quality versus cost for ${cat.id === 'overall' ? 'all domains' : cat.label}. ${visible.length} models plotted.`,
    });

    host.innerHTML = res.svg;
    ctx.pointsById = new Map(visible.map((p) => [p.id, p]));
    ctx.visible = visible;
    ctx.dominatedCount = res.dominatedCount;
  }

  function mainTipHtml(p) {
    const cat = CATEGORY_BY_ID[state.category];
    const selected = state.selected === p.id;
    return `
      <div class="tip-head"><span class="pd" style="background:${p.color}"></span><strong>${esc(p.name)}</strong>${p.open ? '<span class="tip-chip">Open</span>' : ''}</div>
      <div class="tip-row"><span>${cat.id === 'overall' ? 'Overall score' : esc(cat.label) + ' score'}</span><b>${formatScore(p.score)} / 100</b></div>
      <div class="tip-row"><span>Cost per successful task</span><b>${formatCostPrecise(p.cost)}</b></div>
      <div class="tip-row"><span>Estimated cost per task</span><b>${formatCostPrecise(p.taskCost)}</b></div>
      <div class="tip-foot">${selected ? 'Click to unpin the kill zone' : 'Click to pin its kill zone'}</div>
    `;
  }

  function renderCostRows(visible) {
    const ctx = scatterCtx.main;
    const sorted = [...visible].sort((a, b) => a.cost - b.cost || b.score - a.score || a.name.localeCompare(b.name));
    if (!sorted.length) {
      els.costRows.innerHTML = '<div class="rows-empty">No ranked LLMs match these filters.</div>';
      return;
    }
    const min = sorted[0].cost;
    const max = sorted[sorted.length - 1].cost;
    els.costRows.innerHTML = sorted
      .map((p) => {
        const sel = state.selected === p.id;
        const w = barWidth(p.cost, min, max);
        return `
          <button type="button" class="row${sel ? ' is-selected' : ''}" data-model-id="${esc(p.id)}" aria-pressed="${sel}" title="${esc(p.name)} — ${formatCostShort(p.cost)} per successful task (score ${formatScore(p.score)})">
            <span class="pd" style="background:${p.color}"></span>
            <span class="name">${esc(p.name)}</span>
            <span class="track" aria-hidden="true"><span class="fill" style="width:${w}%;background:${p.color}"></span></span>
            <span class="price">${formatCostShort(p.cost)}</span>
          </button>`;
      })
      .join('');
    ctx.sorted = sorted;
  }

  function renderHighlightSelect(visible) {
    const sorted = [...visible].sort((a, b) => b.score - a.score || a.cost - b.cost || a.name.localeCompare(b.name));
    els.select.innerHTML =
      '<option value="">Highlight a model…</option>' +
      sorted.map((p) => `<option value="${esc(p.id)}">${esc(p.name)}</option>`).join('');
    els.select.value = state.selected && visible.some((p) => p.id === state.selected) ? state.selected : '';
    els.select.disabled = sorted.length === 0;
  }

  function pickInsights(points, frontier) {
    if (!points.length) return { top: null, value: null, open: null, budget: null };
    const byQuality = [...points].sort((a, b) => b.score - a.score || a.cost - b.cost || a.name.localeCompare(b.name));
    const top = byQuality[0];
    const front = [...frontier].sort((a, b) => a.cost - b.cost);
    const value = findKnee(front) || top;
    const open = byQuality.find((p) => p.open) || null;
    const budget = front[0] || [...points].sort((a, b) => a.cost - b.cost || b.score - a.score)[0];
    return { top, value, open, budget };
  }

  const ICONS = {
    diamond:
      '<svg width="15" height="15" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M8 1.4 14.6 8 8 14.6 1.4 8 8 1.4Zm0 2.7L4.1 8 8 12.3 11.9 8 8 4.1Z"/></svg>',
    spark:
      '<svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M7.9 1.1c.35 2.8 1.6 4.65 4.9 5.2v1.2c-3.3.55-4.55 2.4-4.9 5.25h-.02C7.53 9.9 6.3 8.05 3 7.5V6.3c3.3-.55 4.53-2.4 4.88-5.2h.02Zm4.8 8.7c.18 1.35.8 2.25 2.4 2.52v.6c-1.6.27-2.22 1.17-2.4 2.52h-.6c-.18-1.35-.8-2.25-2.4-2.52v-.6c1.6-.27 2.22-1.17 2.4-2.52h.6Z"/></svg>',
    hex:
      '<svg width="15" height="15" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M8 1.7 13.5 4.9v6.2L8 14.3l-5.5-3.2V4.9L8 1.7Z"/><path d="M8 5.2v5.6" stroke-linecap="round"/></svg>',
    dollar:
      '<svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M8 1.8v12.4M11.1 4.4c-.6-.8-1.6-1.3-2.9-1.3-1.8 0-3.1.9-3.1 2.4 0 1.6 1.4 2.1 3.2 2.5 1.8.4 3.1.9 3.1 2.4 0 1.5-1.3 2.4-3.2 2.4-1.4 0-2.5-.5-3.2-1.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  };

  function renderInsights(points, frontier) {
    const cat = CATEGORY_BY_ID[state.category];
    const picks = pickInsights(points, frontier);
    const defs = [
      { key: 'top', label: 'Best overall', icon: 'diamond', cls: 'ico-coral', hint: 'Highest score in the current view.' },
      { key: 'value', label: 'Best value', icon: 'spark', cls: 'ico-blue', hint: 'Knee of the value frontier: the biggest quality jump per extra dollar.' },
      { key: 'open', label: 'Best open weights', icon: 'hex', cls: 'ico-pink', hint: 'Highest score among open-weight LLMs in the current view.' },
      { key: 'budget', label: 'Best budget', icon: 'dollar', cls: 'ico-green', hint: 'Cheapest model that is still Pareto-efficient.' },
    ];
    const scoreLabel = cat.id === 'overall' ? 'quality' : `${cat.short.toLowerCase()} score`;

    els.insights.innerHTML = defs
      .map((d) => {
        const p = picks[d.key];
        if (!p) {
          return `
            <div class="insight insight-empty">
              <span class="ico ${d.cls}" aria-hidden="true">${ICONS[d.icon]}</span>
              <span class="insight-text"><small>${d.label}</small><b>No model in view</b><em>Adjust the filters above</em></span>
            </div>`;
        }
        const sel = state.selected === p.id;
        return `
          <button type="button" class="insight${sel ? ' is-selected' : ''}" data-model-id="${esc(p.id)}" aria-pressed="${sel}" title="${esc(d.hint)}">
            <span class="ico ${d.cls}" aria-hidden="true">${ICONS[d.icon]}</span>
            <span class="insight-text">
              <small>${d.label}</small>
              <b>${esc(p.name)}</b>
              <em>${formatScore(p.score)} ${scoreLabel} · ${formatCostShort(p.cost)} / task</em>
            </span>
          </button>`;
      })
      .join('');
  }

  function updateMainMeta(allPoints, visible) {
    const selected = state.selected ? visible.find((p) => p.id === state.selected) : null;
    let dominated = 0;
    if (selected) {
      dominated = visible.filter((p) => p.id !== selected.id && p.x >= selected.x - 1e-9 && p.y <= selected.y + 1e-9).length;
    }
    const parts = [];
    if (!allPoints.length) {
      parts.push('No ranked LLMs for this view.');
    } else if (visible.length === allPoints.length) {
      parts.push(`${visible.length} ranked LLMs`);
    } else {
      parts.push(`Showing ${visible.length} of ${allPoints.length} ranked LLMs`);
    }
    if (meta.counts.pendingLlms) parts.push(`${meta.counts.pendingLlms} pending LiveBench 2.0`);
    if (selected) parts.push(`Selected: ${selected.name} · kill zone: ${dominated} dominated`);
    els.chartMeta.textContent = parts.join(' · ');
    els.clearBtn.hidden = !selected;
  }

  function syncMainControls() {
    // Category chips
    els.chips.querySelectorAll('[data-cat]').forEach((btn) => {
      const active = btn.dataset.cat === state.category;
      btn.classList.toggle('is-active', active);
      btn.setAttribute('aria-pressed', String(active));
    });
    // Model type filter
    els.modelFilter.querySelectorAll('[data-filter]').forEach((btn) => {
      const active = btn.dataset.filter === state.modelFilter;
      btn.classList.toggle('is-active', active);
      btn.setAttribute('aria-pressed', String(active));
    });
    // Provider legend
    els.legend.querySelectorAll('[data-provider]').forEach((btn) => {
      const on = state.activeProviders.has(btn.dataset.provider);
      btn.classList.toggle('is-off', !on);
      btn.setAttribute('aria-pressed', String(on));
    });
    // Select value (options were rebuilt by renderHighlightSelect)
    if (state.selected && els.select.querySelector(`option[value="${CSS.escape(state.selected)}"]`)) {
      els.select.value = state.selected;
    } else {
      els.select.value = '';
    }
  }

  function setMainCategory(categoryId) {
    if (!CATEGORY_BY_ID[categoryId]) return;
    if (state.category === categoryId) return;
    state.category = categoryId;
    if (scatterCtx.main && scatterCtx.main.hideTip) scatterCtx.main.hideTip();
    renderMain();
    const cat = CATEGORY_BY_ID[state.category];
    els.insights.setAttribute('aria-label', `Best picks for ${cat.id === 'overall' ? 'all domains' : cat.label}`);
  }

  function toggleMainSelection(id, fromChart = false) {
    const next = state.selected === id ? null : id;
    state.selected = next;
    if (scatterCtx.main && scatterCtx.main.hideTip) scatterCtx.main.hideTip();
    renderMain();
    if (fromChart) {
      const el = els.chartHost.querySelector(`.pt[data-id="${CSS.escape(id)}"]`);
      if (el) el.focus({ preventScroll: true });
    }
  }

  function showModelOnChart(model) {
    if (!model.livebench) return;
    const hasScore = model.livebench.scores[state.category] != null && model.livebench.costs[state.category];
    if (!hasScore) state.category = 'overall';
    state.activeProviders.add(model.provider);
    if (state.modelFilter === 'open' && !model.open) state.modelFilter = 'all';
    if (state.modelFilter === 'proprietary' && model.open) state.modelFilter = 'all';
    state.selected = model.id;
    closeDialog();
    renderMain();
    const target = $('insights');
    if (target) {
      window.requestAnimationFrame(() => {
        target.scrollIntoView({ behavior: REDUCED_MOTION ? 'auto' : 'smooth', block: 'start' });
      });
    }
    window.setTimeout(() => {
      const el = els.chartHost.querySelector(`.pt[data-id="${CSS.escape(model.id)}"]`);
      if (el) el.focus({ preventScroll: true });
    }, REDUCED_MOTION ? 40 : 420);
  }

  /* ======================================================================
     Media generation section
     ====================================================================== */

  const MEDIA_CONFIG = {
    image: {
      key: 'image',
      modeLabel: 'Image',
      arenaShort: 'Image Arena',
      metric: 'AA-Image-T2I v2.1 · Elo · list price per 1,000 images',
      chartTitle: 'Image generation · Elo vs. cost',
      chartSub:
        'Higher Elo is better: blind pairwise human preference votes. The x-axis is the creator’s API list price per 1,000 images (log scale). Click a point to pin its details and kill zone.',
      rankTitle: 'Cost, ranked · Image',
      rankSub: 'Cost per 1,000 images. Cheapest first. Click a row to highlight a model.',
      colLabel: 'Cost / 1k images',
      xLabel: 'Cost per 1,000 images (USD, log scale) →',
      yLabel: 'Image Arena Elo (higher is better) →',
      unitShort: '1k images',
      sourceHtml: (url) =>
        `<span><b>Source:</b> <a href="${url}" target="_blank" rel="noopener noreferrer">Artificial Analysis Image Arena</a> · AA-Image-T2I v2.1 (text-to-image Elo from blind human votes) · API list price per 1,000 images at default settings.</span><span class="source-right">Media track · separate from LLM scores</span>`,
    },
    video: {
      key: 'video',
      modeLabel: 'Video',
      arenaShort: 'Video Arena',
      metric: 'AA-Video-T2V v2.1 · Elo · list price per minute',
      chartTitle: 'Video generation · Elo vs. cost',
      chartSub:
        'Higher Elo is better: blind pairwise human preference votes on video with audio. The x-axis is the creator’s API list price per minute of generated video (log scale). Click a point to pin its details and kill zone.',
      rankTitle: 'Cost, ranked · Video',
      rankSub: 'Cost per minute of generated video. Cheapest first. Click a row to highlight a model.',
      colLabel: 'Cost / minute',
      xLabel: 'Cost per minute of video (USD, log scale) →',
      yLabel: 'Video Arena Elo (higher is better) →',
      unitShort: 'min',
      sourceHtml: (url) =>
        `<span><b>Source:</b> <a href="${url}" target="_blank" rel="noopener noreferrer">Artificial Analysis Video Arena</a> · AA-Video-T2V v2.1 (text-to-video with audio Elo from blind human votes) · API list price per minute at default settings.</span><span class="source-right">Media track · separate from LLM scores</span>`,
    },
  };

  function mediaArcUrl(mode) {
    return mode === 'image' ? meta.urls.aa_image : meta.urls.aa_video;
  }

  function mediaPointFor(model) {
    const m = model.media;
    const color = providers[model.provider].color;
    return {
      id: model.id,
      model,
      name: model.name,
      label: model.name,
      provider: model.provider,
      open: Boolean(model.open),
      color,
      x: m.cost,
      y: m.elo,
      cost: m.cost,
      elo: m.elo,
      calloutSub: `${m.elo} Elo · ${formatMediaPackPrice(model)}`,
      aria: `${model.name}: ${m.elo} Elo, ${formatMediaPackPrice(model)}`,
    };
  }

  function renderMedia() {
    const mode = state.mediaMode;
    const cfg = MEDIA_CONFIG[mode];
    const ctx = scatterCtx.media;
    if (ctx.hideTip) ctx.hideTip();

    const points = models.filter((m) => m.kind === mode).map(mediaPointFor);
    if (state.mediaSelected && !points.some((p) => p.id === state.mediaSelected)) {
      state.mediaSelected = null;
    }
    const frontier = computeFrontier(points);

    // tabs
    els.mediaTabs.querySelectorAll('[data-media]').forEach((btn) => {
      const active = btn.dataset.media === mode;
      btn.classList.toggle('is-active', active);
      btn.setAttribute('aria-pressed', String(active));
    });

    // copy
    els.mediaMetric.textContent = cfg.metric;
    els.mediaChartTitle.textContent = cfg.chartTitle;
    els.mediaChartSub.textContent = cfg.chartSub;
    els.mediaRankTitle.textContent = cfg.rankTitle;
    els.mediaRankSub.textContent = cfg.rankSub;
    els.mediaColLabel.textContent = cfg.colLabel;
    els.mediaSource.innerHTML = cfg.sourceHtml(mediaArcUrl(mode));

    drawMediaChart(points, frontier, cfg);
    renderMediaRows(points, cfg);
    renderMediaLegend(points);
    renderMediaPick(points, frontier, cfg);
  }

  function drawMediaChart(points, frontier, cfg) {
    const ctx = scatterCtx.media;
    const host = els.mediaHost;
    const width = Math.max(280, Math.floor(host.clientWidth || 620));
    const compact = width < 520;
    const height = compact ? 326 : 352;
    if (!points.length) {
      host.innerHTML = `<div class="chart-empty" style="height:${height}px"><strong>No media models</strong></div>`;
      ctx.pointsById = new Map();
      return;
    }
    const res = buildScatterSvg({
      key: 'media',
      points,
      frontier,
      selectedId: state.mediaSelected,
      width,
      height,
      compact,
      xLabel: cfg.xLabel,
      yLabel: cfg.yLabel,
      xTickFormatter: formatCostTick,
      yTickFormatter: (v) => Math.round(v).toLocaleString('en-US'),
      yClampMax: Infinity,
      showKillZone: true,
      xMaxTicks: compact ? 4 : 9,
      ariaLabel: `${cfg.chartTitle}. ${points.length} models plotted.`,
    });
    host.innerHTML = res.svg;
    ctx.pointsById = new Map(points.map((p) => [p.id, p]));
    ctx.visible = points;
    ctx.cfg = cfg;
  }

  function mediaTipHtml(p) {
    const m = p.model;
    const media = m.media;
    const cfg = scatterCtx.media.cfg;
    const selected = state.mediaSelected === p.id;
    return `
      <div class="tip-head"><span class="pd" style="background:${p.color}"></span><strong>${esc(m.name)}</strong></div>
      <div class="tip-row"><span>${cfg.arenaShort} Elo</span><b>${media.elo}</b></div>
      <div class="tip-row"><span>List price</span><b>${formatMediaPackPrice(m)}</b></div>
      <div class="tip-row"><span>Per ${media.unitLabel}</span><b>${mediaUnitPriceText(m)}</b></div>
      <div class="tip-foot">${selected ? 'Click to unpin' : 'Click to pin details & kill zone'}</div>
    `;
  }

  function renderMediaRows(points) {
    const sorted = [...points].sort((a, b) => a.x - b.x || b.y - a.y || a.name.localeCompare(b.name));
    if (!sorted.length) {
      els.mediaRows.innerHTML = '<div class="rows-empty">No models.</div>';
      return;
    }
    const min = sorted[0].x;
    const max = sorted[sorted.length - 1].x;
    els.mediaRows.innerHTML = sorted
      .map((p) => {
        const sel = state.mediaSelected === p.id;
        const w = barWidth(p.x, min, max);
        return `
          <button type="button" class="row${sel ? ' is-selected' : ''}" data-model-id="${esc(p.id)}" aria-pressed="${sel}" title="${esc(p.name)} — ${p.elo} Elo, ${formatMediaPackPrice(p.model)}">
            <span class="pd" style="background:${p.color}"></span>
            <span class="name"><strong>${esc(p.name)}</strong><small>${p.elo} Elo</small></span>
            <span class="track" aria-hidden="true"><span class="fill" style="width:${w}%;background:${p.color}"></span></span>
            <span class="price">$${p.x.toFixed(2)}</span>
          </button>`;
      })
      .join('');
  }

  function renderMediaLegend(points) {
    const seen = [];
    for (const p of points) if (!seen.includes(p.provider)) seen.push(p.provider);
    els.mediaLegend.innerHTML =
      seen
        .map(
          (pid) =>
            `<span><i class="pd" style="background:${providers[pid].color}"></i>${esc(providers[pid].name)}</span>`
        )
        .join('') + '<span class="frontier-key"><i aria-hidden="true"></i>Value frontier</span>';
  }

  function renderMediaPick(points, frontier, cfg) {
    const front = [...frontier].sort((a, b) => a.x - b.x);
    if (!front.length) {
      els.mediaPick.innerHTML = '';
      return;
    }
    const byElo = [...front].sort((a, b) => b.y - a.y || a.x - b.x);
    const leader = byElo[0];
    const value = front[0];
    const dominated = points.filter((p) => !front.some((f) => f.id === p.id));
    let text;
    if (value.id === leader.id) {
      text = `<b>${esc(value.name)}</b> leads both quality and price (${value.elo} Elo at $${value.x.toFixed(2)}).`;
    } else if (cfg.key === 'image') {
      const ratio = leader.x / value.x;
      text = `<b>${esc(value.name)}</b> is the value anchor: ${value.elo} Elo at $${value.x.toFixed(2)} per 1k images, about ${ratio.toFixed(1)}× cheaper than <b>${esc(leader.name)}</b> (${leader.elo} Elo at $${leader.x.toFixed(2)}).`;
      if (dominated.length) {
        text += ` The other ${dominated.length} image ${dominated.length === 1 ? 'model costs' : 'models cost'} the same or more and score lower, so ${dominated.length === 1 ? 'it is' : 'they are'} outside the frontier.`;
      }
    } else {
      text = `<b>${esc(value.name)}</b> is the lower-cost frontier option (${value.elo} Elo at $${value.x.toFixed(2)}/min); <b>${esc(leader.name)}</b> costs more but leads on quality (${leader.elo} Elo at $${leader.x.toFixed(2)}/min). Both sit on the frontier.`;
    }
    els.mediaPick.innerHTML = `<span class="pick-label">Pareto frontier · ${esc(cfg.modeLabel)}</span>${text}`;
  }

  function toggleMediaSelection(id, fromChart = false) {
    state.mediaSelected = state.mediaSelected === id ? null : id;
    if (scatterCtx.media && scatterCtx.media.hideTip) scatterCtx.media.hideTip();
    renderMedia();
    if (fromChart) {
      const el = els.mediaHost.querySelector(`.pt[data-id="${CSS.escape(id)}"]`);
      if (el) el.focus({ preventScroll: true });
    }
  }

  function setMediaMode(mode) {
    if (!MEDIA_CONFIG[mode] || state.mediaMode === mode) return;
    state.mediaMode = mode;
    state.mediaSelected = null;
    if (scatterCtx.media && scatterCtx.media.hideTip) scatterCtx.media.hideTip();
    renderMedia();
  }

  function showModelInMedia(model) {
    if (model.kind !== 'image' && model.kind !== 'video') return;
    state.mediaMode = model.kind;
    state.mediaSelected = model.id;
    closeDialog();
    renderMedia();
    const target = $('media');
    if (target) {
      window.requestAnimationFrame(() => {
        target.scrollIntoView({ behavior: REDUCED_MOTION ? 'auto' : 'smooth', block: 'start' });
      });
    }
    window.setTimeout(() => {
      const el = els.mediaHost.querySelector(`.pt[data-id="${CSS.escape(model.id)}"]`);
      if (el) el.focus({ preventScroll: true });
    }, REDUCED_MOTION ? 40 : 420);
  }

  /* ======================================================================
     Model directory
     ====================================================================== */

  function getChipTags(model) {
    if (model.kind !== 'llm') return model.tag ? [model.tag] : [];
    const tags = [];
    if (model.tag && model.tag !== 'OPEN') tags.push(model.tag);
    if (model.open && model.tag !== 'OMNI') tags.push('OPEN');
    if (!model.livebench) tags.push('PENDING');
    return [...new Set(tags)];
  }

  function labSummary(pid, fullList) {
    const llms = fullList.filter((m) => m.kind === 'llm').length;
    const media = fullList.filter((m) => m.kind !== 'llm').length;
    const total = fullList.length;
    if (llms && media) return `${total} models · ${llms} LLM + ${media} media`;
    if (media) return `${total} models · Media`;
    return `${total} models · LLM`;
  }

  function matchesDirType(model) {
    if (state.dirFilter === 'llm') return model.kind === 'llm';
    if (state.dirFilter === 'media') return model.kind !== 'llm';
    if (state.dirFilter === 'open') return model.kind === 'llm' && Boolean(model.open);
    return true;
  }

  function renderDirectory() {
    const query = normalizeSearch(state.dirQuery);
    const tokens = query ? query.split(' ') : [];
    const matchesQuery = (m) => {
      if (!tokens.length) return true;
      const haystack = normalizeSearch(
        [m.name, m.role, providers[m.provider].name, m.kind, m.kind === 'llm' ? 'llm text' : 'media', m.open ? 'open weights' : 'proprietary', m.note || '', m.livebench ? 'ranked' : 'pending'].join(' ')
      );
      return tokens.every((t) => haystack.includes(t));
    };

    const visibleModels = models.filter((m) => matchesDirType(m) && matchesQuery(m));
    const html = [];
    for (const pid of PROVIDER_IDS) {
      const full = models.filter((m) => m.provider === pid);
      const list = visibleModels.filter((m) => m.provider === pid);
      if (!list.length) continue;
      const p = providers[pid];
      const countText = list.length === full.length ? labSummary(pid, full) : `${list.length} of ${full.length} shown`;
      const chips = list
        .map((m) => {
          const tags = getChipTags(m);
          const pending = m.kind === 'llm' && !m.livebench;
          const tagHtml = tags.map((t) => `<span class="tag tag-${t}">${t}</span>`).join('');
          return `<button type="button" class="mchip${pending ? ' is-pending' : ''}" data-model-id="${esc(m.id)}" title="Open the profile for ${esc(m.name)}"><span class="mname">${esc(m.name)}</span>${tagHtml}</button>`;
        })
        .join('');
      html.push(`
        <div class="lab-row" data-provider="${pid}">
          <div class="lab-info">
            <span class="pd" style="background:${p.color}"></span>
            <div><div class="lab-name">${esc(p.name)}</div><span class="lab-count">${esc(countText)}</span></div>
          </div>
          <div class="mchips">${chips}</div>
        </div>`);
    }

    els.dirRows.innerHTML = html.join('');
    els.dirRows.hidden = visibleModels.length === 0;
    els.dirEmpty.hidden = visibleModels.length !== 0;
    els.dirShowing.textContent = `Showing ${visibleModels.length} of ${models.length} models.`;
  }

  function syncDirControls() {
    els.dirFilter.querySelectorAll('[data-type]').forEach((btn) => {
      const active = btn.dataset.type === state.dirFilter;
      btn.classList.toggle('is-active', active);
      btn.setAttribute('aria-pressed', String(active));
    });
  }

  function resetDirectory() {
    state.dirQuery = '';
    state.dirFilter = 'all';
    els.dirSearch.value = '';
    syncDirControls();
    renderDirectory();
    els.dirSearch.focus();
  }

  /* ======================================================================
     Model profile dialog
     ====================================================================== */

  function tagTone(tag) {
    switch (tag) {
      case 'FLAGSHIP':
      case 'LATEST':
        return 'flagship';
      case 'OPEN':
        return 'open';
      case 'PENDING':
        return 'pending';
      case 'IMAGE':
        return 'image';
      case 'VIDEO':
        return 'video';
      case 'OMNI':
        return 'omni';
      default:
        return 'pending';
    }
  }

  function modalTagsFor(model) {
    const tags = [];
    if (model.kind === 'llm') {
      if (model.tag && model.tag !== 'OPEN') tags.push(model.tag);
      if (model.open) tags.push('OPEN');
      if (!model.livebench) tags.push('PENDING');
    } else {
      if (model.tag) tags.push(model.tag);
      if (model.open) tags.push('OPEN');
    }
    return [...new Set(tags)];
  }

  function llmMetaBoxes(model) {
    const lb = model.livebench;
    const priceMain =
      model.price.in == null || model.price.out == null
        ? 'Hosted API varies'
        : `${formatListPrice(model.price.in)} in · ${formatListPrice(model.price.out)} out`;
    const priceSub = model.price.note || 'USD per 1M tokens, standard list price';
    const accessMain = model.open ? 'Open weights' : 'Proprietary';
    const accessSub = model.open ? 'Weights downloadable; prices are hosted APIs.' : 'Available through the provider API.';
    let scoreMain = 'Pending evaluation';
    let scoreSub = 'Not yet scored on LiveBench 2.0';
    if (lb) {
      scoreMain = `Overall ${formatScore(lb.scores.overall)} / 100`;
      scoreSub = `${formatCostShort(lb.costs.overall.success)} per successful task`;
    }
    return `
      <div class="meta-box"><small>List price · per 1M tokens</small><b>${esc(priceMain)}</b><span>${esc(priceSub)}</span></div>
      <div class="meta-box"><small>Context window</small><b>${model.context ? esc(model.context) + ' tokens' : 'Not stated'}</b><span>${model.open ? 'Open-weight release' : 'Provider-hosted model'}</span></div>
      <div class="meta-box"><small>Access</small><b>${esc(accessMain)}</b><span>${esc(accessSub)}</span></div>
      <div class="meta-box"><small>LiveBench 2.0</small><b>${esc(scoreMain)}</b><span>${esc(scoreSub)}</span></div>
    `;
  }

  function mediaMetaBoxes(model) {
    const m = model.media;
    const priceMain = formatMediaPackPrice(model);
    const priceSub = model.kind === 'image' ? `$${m.unitCost.toFixed(3)} per image at default settings` : `${formatCostShort(m.cost / 60)} per second of generated video`;
    const arenaName = model.kind === 'image' ? 'AA-Image-T2I v2.1' : 'AA-Video-T2V v2.1';
    return `
      <div class="meta-box"><small>API list price</small><b>${esc(priceMain)}</b><span>${esc(priceSub)}</span></div>
      <div class="meta-box"><small>Arena Elo</small><b>${m.elo}</b><span>${esc(arenaName)} · blind human votes</span></div>
      <div class="meta-box"><small>Modality</small><b>${model.kind === 'image' ? 'Image generation' : 'Video generation'}</b><span>${model.kind === 'image' ? 'Text-to-image at 1024×1024' : 'Text-to-video with audio'}</span></div>
      <div class="meta-box"><small>Released</small><b>${esc(m.release || '—')}</b><span>${model.open ? 'Open weights available' : 'Hosted API'}</span></div>
    `;
  }

  function llmDetailBars(model) {
    const lb = model.livebench;
    const rows = [];
    const scopes = ['overall', ...LB_CATEGORIES.map((c) => c.id)];
    for (const scope of scopes) {
      const label = scope === 'overall' ? 'All domains' : CATEGORY_BY_ID[scope].label;
      const score = lb.scores[scope];
      const cost = lb.costs[scope];
      const costText = cost ? formatCostShort(cost.success) : '—';
      const active = state.category === scope;
      rows.push(`
        <div class="detail-row${active ? ' is-active' : ''}">
          <span class="d-label">${esc(label)}</span>
          <span class="d-track" aria-hidden="true"><span class="d-fill" style="width:${score == null ? 0 : Math.max(0, Math.min(100, score))}%"></span></span>
          <span class="d-score">${score == null ? '—' : formatScore(score)}</span>
          <span class="d-cost">${costText} / task</span>
        </div>`);
    }
    return `
      <div class="modal-section-head">
        <span class="modal-section-title">LiveBench 2.0 · suite scores</span>
        <span class="modal-section-hint">Score · cost per successful task</span>
      </div>
      <div class="detail-bars">${rows.join('')}</div>
      <p class="modal-note">Overall weights: Long Agentic 2×; Coding and Design 1.5×; Reasoning, Browser, Data Analysis and Research 1×. Task costs are estimated from measured token use at list prices. <b>LiveBench 2.0 release ${esc(formatRelease(meta.livebenchRelease))}.</b>${model.note ? ' ' + esc(model.note) : ''}</p>
    `;
  }

  function modelDialogHtml(model) {
    const p = providers[model.provider];
    const tags = modalTagsFor(model);
    const tagsHtml = tags.map((t) => `<span class="modal-tag tone-${tagTone(t)}">${esc(t)}</span>`).join('');
    const typeLabel = model.kind === 'llm' ? 'LLM' : model.kind === 'image' ? 'Image model' : 'Video model';
    const eyebrow = `${esc(p.name)} · ${typeLabel}${model.kind === 'llm' ? (model.open ? ' · Open weights' : '') : ''}`;

    let metaHtml = '';
    let bodyHtml = '';
    let actions = [];

    if (model.kind === 'llm') {
      metaHtml = llmMetaBoxes(model);
      if (model.livebench) {
        bodyHtml = llmDetailBars(model);
        const pricingLabel = model.pricingUrl && model.pricingUrl.includes('artificialanalysis.ai') ? 'Pricing data ↗' : 'List pricing ↗';
        actions.push(`<a class="btn" href="${esc(model.pricingUrl || meta.urls.aa_models)}" target="_blank" rel="noopener noreferrer">${pricingLabel}</a>`);
        actions.push(`<a class="btn" href="${esc(meta.urls.livebench)}" target="_blank" rel="noopener noreferrer">LiveBench 2.0 ↗</a>`);
        actions.push(`<button type="button" class="btn btn-primary" data-action="show-chart" data-id="${esc(model.id)}">Show on chart ↑</button>`);
      } else {
        bodyHtml = `
          <div class="modal-section-head"><span class="modal-section-title">Ranking status</span><span class="modal-section-hint">Not plotted</span></div>
          <p class="modal-note" style="margin-top:0">This model does not have a published LiveBench 2.0 score and task-cost row yet, so it is listed for reference but excluded from the scatter, the cost ranking and the picks. It will appear automatically after the next data refresh once LiveBench publishes a result.</p>`;
        actions.push(`<a class="btn" href="${esc(model.pricingUrl || meta.urls.aa_models)}" target="_blank" rel="noopener noreferrer">Pricing source ↗</a>`);
        actions.push(`<button type="button" class="btn btn-primary" data-action="show-directory" data-id="${esc(model.id)}">Back to directory</button>`);
      }
    } else {
      metaHtml = mediaMetaBoxes(model);
      const arenaName = model.kind === 'image' ? 'AA-Image-T2I v2.1' : 'AA-Video-T2V v2.1';
      bodyHtml = `
        <div class="modal-section-head"><span class="modal-section-title">Why it sits on the frontier</span><span class="modal-section-hint">Media track</span></div>
        <p class="modal-note" style="margin-top:0">Quality is the ${esc(arenaName)} Elo: blind pairwise human votes on generated ${model.kind === 'image' ? 'images' : 'videos with audio'}. Cost is the creator’s API list price per ${esc(mediaCostNoun(model))}. It does not compete with text or coding scores.${model.note ? ' ' + esc(model.note) : ''}</p>`;
      actions.push(`<a class="btn" href="${esc(model.pricingUrl || mediaArcUrl(model.kind))}" target="_blank" rel="noopener noreferrer">Arena leaderboard ↗</a>`);
      actions.push(`<a class="btn" href="${esc(meta.urls.livebench)}" target="_blank" rel="noopener noreferrer">About LiveBench ↗</a>`);
      actions.push(`<button type="button" class="btn btn-primary" data-action="show-media" data-id="${esc(model.id)}">Show in Media ↑</button>`);
    }

    return `
      <div class="modal-scroll">
        <div class="modal-head">
          <div>
            <div class="modal-eyebrow"><span class="pd" style="background:${p.color}"></span>${eyebrow}</div>
            <h2 class="modal-title" id="dialog-title">${esc(model.name)}</h2>
            <p class="modal-role">${esc(model.role)}</p>
            ${tagsHtml ? `<div class="modal-tags">${tagsHtml}</div>` : ''}
          </div>
          <button type="button" class="modal-close" data-action="close" aria-label="Close model profile">×</button>
        </div>
        <div class="modal-meta">${metaHtml}</div>
        ${bodyHtml}
        <p class="modal-note">Prices verified ${esc(formatVerified(meta.pricingVerified))}. Data snapshot built ${esc(formatDateUTC(meta.generatedAt))}. Source links open in a new tab.</p>
      </div>
      <div class="modal-actions"><span class="btn-spacer"></span>${actions.join('')}</div>
    `;
  }

  function openModelDialog(id, trigger) {
    const model = MODEL_BY_ID.get(id);
    if (!model) return;
    state.lastFocus = trigger || document.activeElement;
    els.modalCard.innerHTML = modelDialogHtml(model);
    if (typeof els.dialog.showModal === 'function') {
      if (!els.dialog.open) els.dialog.showModal();
    } else {
      els.dialog.setAttribute('open', '');
    }
    document.body.classList.add('modal-open');
    const scroll = els.modalCard.querySelector('.modal-scroll');
    if (scroll) scroll.scrollTop = 0;
    const closeBtn = els.modalCard.querySelector('.modal-close');
    if (closeBtn) closeBtn.focus({ preventScroll: true });
  }

  function closeDialog() {
    if (typeof els.dialog.close === 'function') {
      if (els.dialog.open) els.dialog.close();
    } else {
      els.dialog.removeAttribute('open');
      document.body.classList.remove('modal-open');
    }
  }

  /* ======================================================================
     Static metadata, chips, weights and sources
     ====================================================================== */

  function renderHeaderMeta() {
    const built = meta.generatedAt;
    const date = formatDateUTC(built);
    els.navUpdated.textContent = `Updated ${date}`;
    els.mobileUpdated.textContent = `Updated ${date} · snapshot v${meta.version}`;
    els.statTotal.textContent = String(meta.counts.total);
    els.statLabs.textContent = String(Object.keys(providers).length);
    els.statDomains.textContent = String(categories.length - 1);
    const heroTotal = $('hero-total');
    const heroLabs = $('hero-labs');
    const heroRanked = $('hero-ranked');
    const heroMedia = $('hero-media');
    const heroPending = $('hero-pending');
    if (heroTotal) heroTotal.textContent = String(meta.counts.total);
    if (heroLabs) heroLabs.textContent = String(Object.keys(providers).length);
    if (heroRanked) heroRanked.textContent = String(meta.counts.rankedLlms);
    if (heroMedia) heroMedia.textContent = String(meta.counts.media);
    if (heroPending) heroPending.textContent = String(meta.counts.pendingLlms);

    els.buildStamp.textContent = `Data build · ${date} · ${formatTimeUTC(built)}`;
    els.buildDetail.textContent = `LiveBench 2.0 release ${formatRelease(meta.livebenchRelease)} · prices verified ${formatVerified(meta.pricingVerified)}`;

    const lb = meta.attribution.livebench;
    els.sourceRows.innerHTML = `
      <a class="source-row" href="${esc(lb.url)}" target="_blank" rel="noopener noreferrer">
        <span class="left"><span class="pd" style="background:#2A4BD7"></span><span>${esc(lb.name)} · quality &amp; task costs (${esc(lb.license)})</span></span>
        <span class="status">${meta.counts.rankedLlms} LLMs ranked</span>
      </a>
      <a class="source-row" href="${esc(meta.urls.aa_image)}" target="_blank" rel="noopener noreferrer">
        <span class="left"><span class="pd" style="background:#D97757"></span><span>Artificial Analysis Image Arena · image Elo</span></span>
        <span class="status">${meta.counts.images} models</span>
      </a>
      <a class="source-row" href="${esc(meta.urls.aa_video)}" target="_blank" rel="noopener noreferrer">
        <span class="left"><span class="pd" style="background:#2F9E6B"></span><span>Artificial Analysis Video Arena · video Elo</span></span>
        <span class="status">${meta.counts.videos} models</span>
      </a>
      <div class="source-row">
        <span class="left"><span class="pd" style="background:#22C55E"></span><span>Official provider pricing pages</span></span>
        <span class="status neutral">Verified ${esc(formatVerified(meta.pricingVerified))}</span>
      </div>
      <div class="source-row">
        <span class="left"><span class="pd" style="background:#94A3B8"></span><span>Pending LiveBench 2.0 evaluation</span></span>
        <span class="status neutral">${meta.counts.pendingLlms} LLMs</span>
      </div>
    `;

    els.footerSources.innerHTML = `Quality &amp; task costs: <a href="${esc(lb.url)}" target="_blank" rel="noopener noreferrer">${esc(lb.name)}</a> (${esc(lb.license)}) · Image &amp; video Elo: Artificial Analysis Arenas · Prices: official provider pages · Snapshot v${esc(meta.version)} · Not affiliated with any provider or benchmark.`;
  }

  function renderLegend() {
    els.legend.innerHTML = PROVIDER_IDS.map(
      (pid) =>
        `<button type="button" class="legend-item" data-provider="${esc(pid)}" aria-pressed="true" title="Show or hide ${esc(providers[pid].name)} in the chart and cost ranking."><span class="pd" style="background:${providers[pid].color}"></span>${esc(providers[pid].name)}</button>`
    ).join('');
  }

  function renderCategoryChips() {
    const html = categories
      .map(
        (c) =>
          `<button type="button" class="chip${c.id === state.category ? ' is-active' : ''}" data-cat="${esc(c.id)}" aria-pressed="${c.id === state.category}" title="${esc(c.description)}">${esc(c.label)}</button>`
      )
      .join('');
    els.chips.innerHTML = html + '<a class="chip chip-media" href="#media">Media generation <span aria-hidden="true">↓</span></a>';
  }

  function renderWeights() {
    const max = Math.max(...LB_CATEGORIES.map((c) => c.weightPct));
    els.weights.innerHTML = LB_CATEGORIES.map(
      (c) =>
        `<div class="w-row"><span>${esc(c.label)}</span><span class="w-track" aria-hidden="true"><span class="w-fill" style="width:${Math.round((c.weightPct / max) * 100)}%"></span></span><span class="w-val">${c.weightPct}%</span></div>`
    ).join('');
  }

  function renderStaticSources() {
    const lb = meta.attribution.livebench;
    els.chartSource.innerHTML = `<span><b>Source:</b> <a href="${esc(lb.url)}" target="_blank" rel="noopener noreferrer">${esc(lb.name)}</a> (${esc(lb.license)}) · release ${esc(formatRelease(meta.livebenchRelease))} · cost per successful task from its measured task costs. ${meta.counts.rankedLlms} of ${meta.counts.llms} LLMs ranked, ${meta.counts.pendingLlms} pending.</span><a class="source-right" href="#methodology">Methodology ↓</a>`;
    els.pendingNote.innerHTML = meta.counts.pendingLlms
      ? `<b>Awaiting LiveBench 2.0 evaluation (not plotted):</b> ${models
          .filter((m) => m.kind === 'llm' && !m.livebench)
          .map((m) => esc(m.name))
          .join(' · ')}.`
      : '';
  }

  /* ======================================================================
     Project advisor — "which model fits my project?"
     ====================================================================== */

  const ADVISOR_NEEDS = {
    video: {
      track: 'media',
      labels: { fr: 'Création vidéo', en: 'Video creation' },
      terms: [
        'video', 'videos', 'film', 'films', 'clip', 'clips', 'reel', 'reels', 'short', 'shorts',
        'montage', 'tournage', 'motion', 'animation', 'animations', 'storyboard', 'tiktok', 'youtube',
        'spot', 'spot publicitaire', 'spots', 'voix off', 'voiceover', 'sous-titres', 'subtitles',
        'video marketing', 'video publicitaire', 'videos publicitaires', 'publicite video',
        'generation video', 'generative video', 'ai video', 'ia video',
      ],
    },
    image: {
      track: 'media',
      labels: { fr: 'Création d’images', en: 'Image creation' },
      terms: [
        'image', 'images', 'photo', 'photos', 'photographie', 'logo', 'logos', 'visuel', 'visuels',
        'packshot', 'packshots', 'illustration', 'illustrations', 'banniere', 'bannieres', 'miniature',
        'miniatures', 'thumbnail', 'thumbnails', 'affiche', 'affiches', 'poster', 'posters',
        'graphisme', 'graphismes', 'graphics', 'artwork', 'concept art', 'mockup', 'mockups', 'retouche',
        'image editing', 'image generation', 'generation d images', 'visuel produit', 'visuels produits',
      ],
    },
    coding: {
      track: 'llm',
      suiteWeights: { coding: 3, long_agentic: 1, reasoning: 0.5 },
      labels: { fr: 'Développement / code', en: 'Software & coding' },
      terms: [
        'code', 'coder', 'coding', 'developer', 'developpeur', 'developpeuse', 'dev', 'app', 'apps',
        'application', 'applications', 'site', 'sites', 'site web', 'site internet', 'website', 'websites',
        'web app', 'saas', 'api', 'logiciel', 'logiciels', 'software', 'frontend', 'backend', 'fullstack',
        'full-stack', 'react', 'next.js', 'nextjs', 'vue', 'python', 'javascript', 'typescript', 'html',
        'css', 'bug', 'bugs', 'feature', 'features', 'plugin', 'landing page', 'page de vente', 'refonte',
        'mvp', 'prototype', 'algorithme', 'script', 'scripts',
      ],
    },
    agentic: {
      track: 'llm',
      suiteWeights: { long_agentic: 3, browser: 1.5, coding: 1.5 },
      labels: { fr: 'Automatisation & agents', en: 'Automation & agents' },
      terms: [
        'automatisation', 'automatiser', 'automatise', 'automation', 'automate', 'workflow', 'workflows',
        'agent', 'agents', 'agentic', 'tache repetitive', 'taches repetitives', 'repetitive', 'integration',
        'integrations', 'n8n', 'zapier', 'make.com', 'pipeline', 'pipelines', 'process', 'processus',
        'multi-etapes', 'multi-step', 'long running', 'long-horizon', 'orchestration', 'rpa',
      ],
    },
    data: {
      track: 'llm',
      suiteWeights: { data_analysis: 3, research: 1, reasoning: 0.5 },
      labels: { fr: 'Analyse de données', en: 'Data analysis' },
      terms: [
        'donnee', 'donnees', 'data', 'dataset', 'datasets', 'excel', 'tableur', 'tableurs', 'spreadsheet',
        'spreadsheets', 'csv', 'tableau', 'tableaux', 'tableau de bord', 'tableaux de bord', 'dashboard',
        'dashboards', 'kpi', 'kpis', 'analyse', 'analyser', 'analysis', 'analytics', 'reporting', 'sql',
        'bi', 'business intelligence', 'financier', 'financiere', 'finance', 'comptabilite', 'comptable',
        'prevision', 'previsions', 'forecast',
      ],
    },
    research: {
      track: 'llm',
      suiteWeights: { research: 3, reasoning: 1.5, long_agentic: 1, data_analysis: 0.5 },
      labels: { fr: 'Recherche & rapports', en: 'Research & reports' },
      terms: [
        'recherche', 'recherches', 'research', 'etude', 'etudes', 'veille', 'benchmark', 'benchmarks',
        'analyse de marche', 'market research', 'rapport', 'rapports', 'report', 'reports', 'synthese',
        'syntheses', 'memoire', 'these', 'academique', 'academic', 'litterature', 'documentation',
        'state of the art', 'competitive analysis', 'analyse concurrentielle',
      ],
    },
    design: {
      track: 'llm',
      suiteWeights: { design: 3, research: 1 },
      labels: { fr: 'Présentations & documents', en: 'Slides & documents' },
      terms: [
        'presentation', 'presentations', 'slides', 'slide', 'powerpoint', 'deck', 'decks', 'pitch deck',
        'pitch', 'pdf', 'document', 'documents', 'mise en page', 'layout', 'brochure', 'brochures',
        'flyer', 'flyers', 'charte graphique', 'branding', 'template', 'templates', 'rapport annuel',
      ],
    },
    browser: {
      track: 'llm',
      suiteWeights: { browser: 3, long_agentic: 1.5, coding: 1 },
      labels: { fr: 'Automatisation navigateur', en: 'Browser automation' },
      terms: [
        'scraping', 'scraper', 'web scraping', 'navigateur', 'browser', 'test ui', 'tests ui', 'e2e',
        'playwright', 'selenium', 'puppeteer', 'remplir des formulaires', 'form filling', 'web automation',
        'computer use', 'navigation web',
      ],
    },
    reasoning: {
      track: 'llm',
      suiteWeights: { reasoning: 3, research: 1, long_agentic: 0.5 },
      labels: { fr: 'Raisonnement & stratégie', en: 'Reasoning & strategy' },
      terms: [
        'raisonnement', 'reasoning', 'logique', 'logic', 'strategie', 'strategy', 'math', 'maths',
        'mathematiques', 'probleme complexe', 'problemes complexes', 'problem solving', 'plan', 'audit',
        'conseil', 'consulting', 'decision', 'decisions', 'analyse critique', 'critical thinking',
        'physique', 'physics', 'science', 'sciences',
      ],
    },
    text: {
      track: 'llm',
      suiteWeights: { research: 2, reasoning: 1, design: 0.5 },
      labels: { fr: 'Rédaction & marketing', en: 'Writing & marketing' },
      terms: [
        'redaction', 'rediger', 'copywriting', 'copywriter', 'contenu', 'contenus', 'content', 'article',
        'articles', 'blog', 'blogs', 'newsletter', 'newsletters', 'email', 'emails', 'e-mail', 'e-mails',
        'post', 'posts', 'reseaux sociaux', 'social media', 'seo', 'traduction', 'traduire', 'translation',
        'storytelling', 'description produit', 'descriptions produit', 'description de produit',
        'fiche produit', 'fiches produit', 'annonce', 'annonces', 'publicite', 'publicites',
        'publicitaire', 'publicitaires', 'ad copy', 'ads', 'copy',
      ],
    },
  };

  const ADVISOR_NEED_ORDER = ['video', 'image', 'coding', 'agentic', 'data', 'research', 'design', 'browser', 'reasoning', 'text'];
  const ADVISOR_PRIORITIES = ['value', 'quality', 'budget', 'open'];
  const ADVISOR_VOLUME_COUNTS = { llm: [10, 100, 1000], image: [20, 100, 1000], video: [2, 10, 60] };
  const ADVISOR_ECOMMERCE_TERMS = [
    'e-commerce', 'ecommerce', 'e commerce', 'boutique', 'boutiques', 'boutique en ligne', 'shopify',
    'woocommerce', 'amazon', 'dropshipping', 'marketplace', 'site marchand', 'magasin en ligne',
    'online store', 'online shop', 'e-shop', 'eshop', 'retail', 'packshot', 'packshots', 'fiche produit',
    'fiches produit', 'vente en ligne', 'commerce en ligne', 'vendre en ligne',
  ];

  const ADVISOR_TEXT = {
    fr: {
      kicker: 'Conseiller de projet · le bon modèle pour votre usage',
      title: 'Quel modèle IA correspond à votre projet ?',
      sub: 'Décrivez votre projet en une phrase. Répondez à deux questions. Obtenez le modèle qui vous apporte le meilleur rapport qualité/prix — à partir des mêmes données que les graphiques ci-dessus.',
      footnote: 'Aucune donnée n’est envoyée : la recommandation est calculée dans votre navigateur à partir des données de la page.',
      step1Title: 'Décrivez votre projet',
      step1Help: 'Une phrase suffit. Vous pouvez écrire en français ou en anglais.',
      inputLabel: 'Votre projet',
      placeholder: "Ex. : mon projet est la création de vidéos professionnelles pour l'e-commerce…",
      examplesLabel: 'Exemples rapides :',
      examples: [
        "Mon projet est la création de vidéos professionnelles pour l'e-commerce.",
        'Je veux développer une application web SaaS avec une API et un tableau de bord.',
        'Je dois automatiser des workflows et remplir des formulaires sur des sites web.',
        'Je dois analyser des fichiers Excel et produire un rapport financier.',
        'Je cherche à créer des visuels et des images produits pour ma boutique en ligne.',
      ],
      find: 'Trouver mon modèle',
      errorEmpty: 'Décrivez votre projet en quelques mots pour continuer.',
      step2Title: 'Affinons votre recommandation',
      understood: 'J’ai compris :',
      needUnknown: 'Votre projet (à préciser)',
      chooseNeed: 'Quel est le livrable principal ?',
      chooseNeedHint: 'Plusieurs pistes sont possibles — choisissez celle qui compte le plus.',
      priorityTitle: 'Qu’est-ce qui compte le plus pour vous ?',
      priorityHint: 'Un seul choix.',
      priorities: {
        value: { title: 'Meilleur rapport qualité/prix', sub: 'Le meilleur équilibre pour la plupart des projets.' },
        quality: { title: 'Qualité maximale', sub: 'Le meilleur résultat, quel que soit le coût.' },
        budget: { title: 'Coût le plus bas', sub: 'Le moins cher qui reste sur la frontière qualité/prix.' },
        open: { title: 'Open weights uniquement', sub: 'Modèles téléchargeables et hébergeables.' },
      },
      volume: {
        llm: {
          title: 'Combien de tâches prévoyez-vous par mois ?',
          hint: 'Une tâche = une demande réussie. Estimation indicative.',
          options: ['≈ 10 tâches / mois', '≈ 100 tâches / mois', '≈ 1 000 tâches / mois', 'Je ne sais pas'],
          unit: 'tâches réussies',
        },
        image: {
          title: 'Combien d’images prévoyez-vous de générer par mois ?',
          hint: 'Estimation basée sur le prix liste par image.',
          options: ['≈ 20 images / mois', '≈ 100 images / mois', '≈ 1 000 images / mois', 'Je ne sais pas'],
          unit: 'images',
        },
        video: {
          title: 'Combien de minutes de vidéo prévoyez-vous de générer par mois ?',
          hint: 'Estimation basée sur le prix liste par minute.',
          options: ['≈ 2 min / mois', '≈ 10 min / mois', '≈ 60 min / mois', 'Je ne sais pas'],
          unit: 'minutes de vidéo',
        },
      },
      back: '← Modifier mon projet',
      recommend: 'Voir ma recommandation',
      resultEyebrow: 'Votre recommandation',
      stats: { quality: 'Qualité', price: 'Prix liste', monthly: 'Budget estimé' },
      monthlyUnknown: 'Volume non précisé',
      altLabels: { value: 'Meilleur rapport qualité/prix', quality: 'Qualité maximale', budget: 'Coût le plus bas', open: 'Open weights uniquement' },
      proprietaryOk: 'Modèle propriétaire (si acceptable)',
      addonText: 'En complément :',
      forNeed: { text: 'pour les scripts, descriptions produits et annonces', video: 'pour la création vidéo', image: 'pour la création d’images' },
      btnShowChart: 'Voir sur la page ↑',
      btnProfile: 'Voir la fiche complète',
      btnEdit: 'Modifier mes réponses',
      btnRestart: 'Recommencer',
      fallbackOpen: 'Aucun modèle open weights n’est disponible dans notre sélection pour ce besoin ; voici le meilleur choix disponible à la place.',
      summaryContexts: { ecommerce: 'E-commerce' },
      disclaimer: 'Recommandation calculée à partir des scores LiveBench 2.0, des Elo des Arènes Artificial Analysis et des prix listes. Le budget mensuel est une estimation API, pas une facture.',
    },
    en: {
      kicker: 'Project advisor · the right model for your use case',
      title: 'Which AI model fits your project?',
      sub: 'Describe your project in one sentence. Answer two quick questions. Get the model that gives you the best quality for the price — using the same live data as the charts above.',
      footnote: 'No data leaves your browser: the recommendation is computed locally from the page’s dataset.',
      step1Title: 'Describe your project',
      step1Help: 'One sentence is enough. You can write in English or French.',
      inputLabel: 'Your project',
      placeholder: 'E.g. I need professional videos for my e-commerce store…',
      examplesLabel: 'Quick examples:',
      examples: [
        'My project is creating professional videos for my e-commerce store.',
        'I want to build a SaaS web app with an API and a dashboard.',
        'I need to automate workflows and fill forms on websites.',
        'I need to analyze spreadsheets and produce a financial report.',
        'I want to create product images and visuals for my online shop.',
      ],
      find: 'Find my model',
      errorEmpty: 'Describe your project in a few words to continue.',
      step2Title: 'Let’s refine your recommendation',
      understood: 'Got it:',
      needUnknown: 'Your project (to refine)',
      chooseNeed: 'What is the main deliverable?',
      chooseNeedHint: 'A few directions are possible — pick the one that matters most.',
      priorityTitle: 'What matters most to you?',
      priorityHint: 'Pick one.',
      priorities: {
        value: { title: 'Best value', sub: 'The best balance for most projects.' },
        quality: { title: 'Top quality', sub: 'The best result, whatever the cost.' },
        budget: { title: 'Lowest cost', sub: 'The cheapest option that stays on the value frontier.' },
        open: { title: 'Open weights only', sub: 'Models you can download and self-host.' },
      },
      volume: {
        llm: {
          title: 'How many tasks do you expect per month?',
          hint: 'One task = one successful request. Rough estimate.',
          options: ['≈ 10 tasks / month', '≈ 100 tasks / month', '≈ 1,000 tasks / month', 'Not sure'],
          unit: 'successful tasks',
        },
        image: {
          title: 'How many images do you plan to generate per month?',
          hint: 'Estimate based on the list price per image.',
          options: ['≈ 20 images / month', '≈ 100 images / month', '≈ 1,000 images / month', 'Not sure'],
          unit: 'images',
        },
        video: {
          title: 'How many minutes of video do you plan to generate per month?',
          hint: 'Estimate based on the list price per minute.',
          options: ['≈ 2 min / month', '≈ 10 min / month', '≈ 60 min / month', 'Not sure'],
          unit: 'minutes of video',
        },
      },
      back: '← Edit my project',
      recommend: 'See my recommendation',
      resultEyebrow: 'Your recommendation',
      stats: { quality: 'Quality', price: 'List price', monthly: 'Estimated budget' },
      monthlyUnknown: 'Volume not specified',
      altLabels: { value: 'Best value', quality: 'Top quality', budget: 'Lowest cost', open: 'Open weights only' },
      proprietaryOk: 'Proprietary model (if acceptable)',
      addonText: 'Also useful:',
      forNeed: { text: 'for scripts, product descriptions & ads', video: 'for video creation', image: 'for image creation' },
      btnShowChart: 'See it on the page ↑',
      btnProfile: 'View full profile',
      btnEdit: 'Edit my answers',
      btnRestart: 'Start over',
      fallbackOpen: 'No open-weight model is available in our selection for this need; here is the best available option instead.',
      summaryContexts: { ecommerce: 'E-commerce' },
      disclaimer: 'Recommendation computed from LiveBench 2.0 scores, Artificial Analysis Arena Elo and list prices. Monthly budget is an API estimate, not an invoice.',
    },
  };

  function advisorT(lang) {
    return ADVISOR_TEXT[lang] || ADVISOR_TEXT.en;
  }

  function advisorNeedLabel(need, lang) {
    const def = ADVISOR_NEEDS[need];
    return def ? def.labels[lang] || def.labels.en : need;
  }

  function advisorTokenize(norm) {
    return new Set(
      norm
        .split(/[^a-z0-9+.#-]+/)
        .map((t) => t.replace(/^[.#+-]+|[.#+-]+$/g, ''))
        .filter(Boolean)
    );
  }

  function advisorHasTerm(norm, tokens, term) {
    const t = normalizeSearch(term);
    if (!t) return false;
    if (t.includes(' ')) {
      const flat = Array.from(tokens).join(' ');
      return (' ' + flat + ' ').includes(' ' + t + ' ');
    }
    return tokens.has(t);
  }

  function advisorDetectLanguage(text) {
    const raw = String(text || '').toLowerCase();
    if (/[àâçéèêëîïôûùüÿœ]/.test(raw)) return 'fr';
    const norm = normalizeSearch(raw);
    const tokens = advisorTokenize(norm);
    const frWords = ['mon', 'ma', 'mes', 'je', 'pour', 'avec', 'des', 'une', 'un', 'le', 'la', 'les', 'projet', 'est', 'creer', 'creation', 'quel', 'quelle', 'meilleur', 'meilleure', 'modele', 'modeles', 'besoin', 'veux', 'souhaite', 'aimerais', 'professionnel', 'professionnelle', 'professionnelles', 'logiciel', 'donnees', 'analyse', 'rapport', 'presentation', 'rediger', 'generer', 'generation', 'sur', 'dans', 'qui', 'que', 'quoi', 'comment', 'pourquoi', 'notre', 'nos', 'vos', 'votre', 'developper', 'developpement', 'entreprise', 'boutique', 'vendre', 'produits', 'produit', 'dois', 'cherche', 'fichiers', 'créer'];
    const enWords = ['my', 'i', 'we', 'need', 'want', 'project', 'build', 'create', 'make', 'for', 'with', 'the', 'an', 'best', 'model', 'models', 'website', 'app', 'data', 'research', 'report', 'presentation', 'content', 'write', 'generate', 'generation', 'professional', 'ecommerce', 'store', 'shop', 'using', 'which', 'what', 'should', 'would', 'like', 'help', 'me', 'our', 'your', 'analyze', 'spreadsheets', 'produce', 'financial', 'automate', 'workflows', 'forms', 'videos', 'images', 'visuals'];
    let fr = 0;
    let en = 0;
    frWords.forEach((w) => { if (tokens.has(normalizeSearch(w))) fr += 1; });
    enWords.forEach((w) => { if (tokens.has(w)) en += 1; });
    if (fr > en && fr > 0) return 'fr';
    if (en > fr && en > 0) return 'en';
    return null;
  }

  function analyzeAdvisorProject(text) {
    const norm = normalizeSearch(text);
    const tokens = advisorTokenize(norm);
    const scores = {};
    for (const [need, def] of Object.entries(ADVISOR_NEEDS)) {
      let hits = 0;
      for (const term of def.terms) {
        if (advisorHasTerm(norm, tokens, term)) hits += 1;
      }
      if (hits > 0) scores[need] = hits;
    }
    const ecommerce = ADVISOR_ECOMMERCE_TERMS.some((term) => advisorHasTerm(norm, tokens, term));
    const ranked = Object.keys(scores).sort(
      (a, b) => scores[b] - scores[a] || ADVISOR_NEED_ORDER.indexOf(a) - ADVISOR_NEED_ORDER.indexOf(b)
    );
    const primary = ranked[0] || null;
    let ambiguous = !primary;
    if (primary && ranked.length > 1) {
      const second = ranked[1];
      const topScore = scores[primary];
      const crossTrack = ADVISOR_NEEDS[primary].track !== ADVISOR_NEEDS[second].track;
      const near = scores[second] >= Math.max(1, topScore - 1);
      if (near && (crossTrack || scores[second] >= topScore)) ambiguous = true;
    }
    return {
      text: String(text || ''),
      scores,
      ranked,
      primary,
      ambiguous,
      contexts: { ecommerce },
    };
  }

  function advisorEffectivePrimary() {
    const adv = state.advisor;
    if (!adv.analysis) return null;
    if (adv.confirmedNeed) return adv.confirmedNeed;
    return adv.analysis.ambiguous ? null : adv.analysis.primary;
  }

  function advisorVolumeKind(need) {
    const def = ADVISOR_NEEDS[need];
    if (!def) return 'llm';
    if (def.track === 'media') return need === 'video' ? 'video' : 'image';
    return 'llm';
  }

  function advisorAddWeights(weights, need, mult) {
    const def = ADVISOR_NEEDS[need];
    if (!def || !def.suiteWeights) return;
    for (const [cid, w] of Object.entries(def.suiteWeights)) {
      weights[cid] = (weights[cid] || 0) + w * mult;
    }
  }

  function buildAdvisorLlmWeights(primaryNeed, analysis) {
    const weights = {};
    advisorAddWeights(weights, primaryNeed, 1);
    const topScore = Math.max(1, (analysis.scores && analysis.scores[primaryNeed]) || 1);
    for (const [need, score] of Object.entries(analysis.scores || {})) {
      if (need === primaryNeed) continue;
      const def = ADVISOR_NEEDS[need];
      if (!def || def.track !== 'llm' || need === 'text') continue;
      if (score >= Math.max(1, topScore * 0.5)) advisorAddWeights(weights, need, 0.5);
    }
    if (primaryNeed !== 'text' && (analysis.contexts.ecommerce || (analysis.scores && analysis.scores.text))) {
      advisorAddWeights(weights, 'text', 0.3);
    }
    return weights;
  }

  function advisorSortQuality(points) {
    return [...points].sort((a, b) => b.y - a.y || a.x - b.x || a.name.localeCompare(b.name));
  }

  function advisorSortCost(points) {
    return [...points].sort((a, b) => a.x - b.x || b.y - a.y || a.name.localeCompare(b.name));
  }

  function advisorUniqueAlternatives(primary, candidates, limit = 2) {
    const seen = new Set([primary.id]);
    const out = [];
    for (const candidate of candidates) {
      if (!candidate || !candidate.point) continue;
      if (seen.has(candidate.point.id)) continue;
      seen.add(candidate.point.id);
      out.push(candidate);
      if (out.length >= limit) break;
    }
    return out;
  }

  function advisorPickLlmByWeights(weights, priority) {
    const points = [];
    for (const model of models) {
      if (model.kind !== 'llm' || !model.livebench) continue;
      const lb = model.livebench;
      let totalW = 0;
      let score = 0;
      let cost = 0;
      for (const [cid, w] of Object.entries(weights)) {
        const s = lb.scores[cid];
        const c = lb.costs[cid];
        if (s == null || !c || c.success == null) continue;
        totalW += w;
        score += s * w;
        cost += c.success * w;
      }
      if (totalW <= 0) continue;
      const sc = score / totalW;
      const co = cost / totalW;
      points.push({
        id: model.id,
        kind: 'llm',
        model,
        name: model.name,
        provider: model.provider,
        open: Boolean(model.open),
        score: sc,
        cost: co,
        x: co,
        y: sc,
      });
    }
    if (!points.length) return null;

    const fullFrontier = computeFrontier(points);
    const openPool = points.filter((p) => p.open);
    let pool = priority === 'open' && openPool.length ? openPool : points;
    let openFallback = priority === 'open' && !openPool.length;
    if (!pool.length) {
      pool = points;
      openFallback = true;
    }
    const frontier = computeFrontier(pool);
    const quality = advisorSortQuality(pool)[0];
    const value = findKnee(frontier) || quality;
    const budget = frontier[0] || advisorSortCost(pool)[0];
    let primary;
    if (priority === 'quality') primary = quality;
    else if (priority === 'budget') primary = budget;
    else if (priority === 'open') primary = openFallback ? value : quality;
    else primary = value;

    const altSource = priority === 'open' ? points : pool;
    const altFrontier = priority === 'open' ? fullFrontier : frontier;
    const alternatives = advisorUniqueAlternatives(primary, [
      { key: 'value', point: findKnee(altFrontier) || quality },
      { key: 'quality', point: advisorSortQuality(altSource)[0] },
      { key: 'budget', point: altFrontier[0] || advisorSortCost(altSource)[0] },
    ]);
    return { primary, alternatives, meta: { fallbackOpen: openFallback, frontier } };
  }

  function advisorPickLlm(primaryNeed, analysis, priority) {
    const weights = buildAdvisorLlmWeights(primaryNeed, analysis);
    return advisorPickLlmByWeights(weights, priority);
  }

  function advisorMediaPoints(kind) {
    const points = [];
    for (const model of models) {
      if (model.kind !== kind) continue;
      const md = model.media;
      points.push({
        id: model.id,
        kind: model.kind,
        model,
        name: model.name,
        provider: model.provider,
        open: Boolean(model.open),
        elo: md.elo,
        cost: md.cost,
        unitCost: md.unitCost,
        x: md.cost,
        y: md.elo,
      });
    }
    return points;
  }

  function advisorPickMedia(kind, priority) {
    const points = advisorMediaPoints(kind);
    if (!points.length) return null;
    const fullFrontier = computeFrontier(points);
    const openPool = points.filter((p) => p.open);
    const openFallback = priority === 'open' && !openPool.length;
    const pool = priority === 'open' && openPool.length ? openPool : points;
    const frontier = computeFrontier(pool);
    const quality = advisorSortQuality(pool)[0];
    const value = findKnee(frontier) || quality;
    const budget = frontier[0] || advisorSortCost(pool)[0];
    let primary;
    if (priority === 'quality') primary = quality;
    else if (priority === 'budget') primary = budget;
    else if (priority === 'open') primary = openFallback ? value : quality;
    else primary = value;

    const alternatives = advisorUniqueAlternatives(primary, [
      { key: 'quality', point: advisorSortQuality(points)[0] },
      { key: 'value', point: findKnee(fullFrontier) || quality },
      { key: 'budget', point: fullFrontier[0] || advisorSortCost(points)[0] },
    ]);
    return { primary, alternatives, meta: { fallbackOpen: openFallback, frontier } };
  }

  function advisorPickAddon(analysis, primaryNeed, priority) {
    const def = ADVISOR_NEEDS[primaryNeed];
    if (!def) return null;
    if (def.track === 'media') {
      const hasWritingContext = analysis.contexts.ecommerce || (analysis.scores.text || 0) > 0;
      if (!hasWritingContext) return null;
      const weights = {};
      advisorAddWeights(weights, 'text', 1);
      const pick = advisorPickLlmByWeights(weights, 'value');
      return pick ? { need: 'text', point: pick.primary } : null;
    }
    for (const mediaNeed of ['video', 'image']) {
      if ((analysis.scores[mediaNeed] || 0) > 0) {
        const pick = advisorPickMedia(mediaNeed, priority === 'quality' ? 'quality' : 'value');
        if (pick) return { need: mediaNeed, point: pick.primary };
      }
    }
    return null;
  }

  function computeAdvisorResult() {
    const adv = state.advisor;
    const analysis = adv.analysis;
    const primaryNeed = advisorEffectivePrimary();
    if (!analysis || !primaryNeed || !adv.priority) return null;
    const def = ADVISOR_NEEDS[primaryNeed];
    if (!def) return null;
    const main = def.track === 'media' ? advisorPickMedia(primaryNeed, adv.priority) : advisorPickLlm(primaryNeed, analysis, adv.priority);
    if (!main) return null;
    const addon = advisorPickAddon(analysis, primaryNeed, adv.priority);
    return {
      need: primaryNeed,
      track: def.track,
      primary: main.primary,
      alternatives: main.alternatives,
      meta: main.meta,
      addon,
    };
  }

  function advisorQualityText(point, lang) {
    if (point.kind === 'llm') return `${formatScore(point.score)}/100`;
    return `${point.elo} Elo`;
  }

  function advisorCostText(point, lang) {
    const fr = lang === 'fr';
    if (point.kind === 'llm') return `${formatCostShort(point.cost)} / ${fr ? 'tâche réussie' : 'successful task'}`;
    if (point.kind === 'image') return `$${point.cost.toFixed(2)} / ${fr ? '1 000 images' : '1k images'}`;
    return `$${point.cost.toFixed(2)} / min`;
  }

  function advisorQualitySource(point, lang) {
    if (point.kind === 'llm') return lang === 'fr' ? 'LiveBench 2.0 · pondéré pour votre projet' : 'LiveBench 2.0 · weighted for your project';
    if (point.kind === 'image') return 'AA-Image-T2I v2.1 · Elo';
    return 'AA-Video-T2V v2.1 · Elo';
  }

  function advisorPriceSource(point, lang) {
    const fr = lang === 'fr';
    if (point.kind === 'llm') return fr ? 'LiveBench 2.0 · estimation aux prix listes' : 'LiveBench 2.0 · list-price estimate';
    if (point.kind === 'image') return fr ? 'Prix API créateur · 1 000 images' : 'Creator API list price · 1k images';
    return fr ? 'Prix API créateur · par minute' : 'Creator API list price · per minute';
  }

  function advisorMonthlyEstimate(point, volume, lang) {
    const T = advisorT(lang);
    const counts = ADVISOR_VOLUME_COUNTS[point.kind];
    if (!counts) return { value: '—', sub: T.monthlyUnknown };
    const idx = Number(volume);
    if (volume === 'unknown' || volume == null || !Number.isInteger(idx) || idx < 0 || idx > 2) {
      return { value: '—', sub: T.monthlyUnknown };
    }
    const n = counts[idx];
    let monthly;
    if (point.kind === 'llm') monthly = point.cost * n;
    else if (point.kind === 'image') monthly = point.unitCost * n;
    else monthly = point.cost * n;
    const unit = T.volume[point.kind].unit;
    return {
      value: `≈ ${formatCostShort(monthly)} / ${lang === 'fr' ? 'mois' : 'month'}`,
      sub: `${lang === 'fr' ? 'pour' : 'for'} ${n.toLocaleString(lang === 'fr' ? 'fr-FR' : 'en-US')} ${unit}`,
    };
  }

  function advisorAltLabel(alt) {
    const T = advisorT(state.advisor.lang);
    const base = T.altLabels[alt.key] || alt.key;
    if (state.advisor.priority === 'open' && alt.point && !alt.point.open) {
      return `${base} · ${T.proprietaryOk}`;
    }
    return base;
  }

  function advisorExplanation(result, lang) {
    const fr = lang === 'fr';
    const p = result.primary;
    const adv = state.advisor;
    const analysis = adv.analysis;
    const rawNeed = advisorNeedLabel(result.need, lang);
    const need = rawNeed.charAt(0).toLowerCase() + rawNeed.slice(1);
    const ctx = analysis.contexts.ecommerce ? (fr ? ' pour l’e-commerce' : ' for e-commerce') : '';
    const q = advisorQualityText(p, lang);
    const c = advisorCostText(p, lang);
    if (p.kind === 'llm') {
      if (adv.priority === 'quality') {
        return fr
          ? `Pour « ${need}${ctx} », <b>${esc(p.name)}</b> obtient le meilleur score pondéré parmi les modèles comparés pour ce profil : <b>${q}</b>, pour ${c}. C’est le choix si la qualité du résultat passe avant le budget.`
          : `For “${need}${ctx}”, <b>${esc(p.name)}</b> gets the highest weighted score among the models compared for this profile: <b>${q}</b>, at ${c}. The right pick when output quality matters more than budget.`;
      }
      if (adv.priority === 'budget') {
        return fr
          ? `Pour « ${need}${ctx} », <b>${esc(p.name)}</b> reste sur la frontière qualité/prix avec le coût le plus bas : <b>${q}</b> pour ${c}.`
          : `For “${need}${ctx}”, <b>${esc(p.name)}</b> stays on the value frontier at the lowest cost: <b>${q}</b> for ${c}.`;
      }
      if (adv.priority === 'open') {
        return fr
          ? `Pour « ${need}${ctx} », <b>${esc(p.name)}</b> est le meilleur modèle open weights de notre sélection : <b>${q}</b> pour ${c}.`
          : `For “${need}${ctx}”, <b>${esc(p.name)}</b> is the highest-scoring open-weight model in our selection: <b>${q}</b> for ${c}.`;
      }
      return fr
        ? `Pour « ${need}${ctx} », <b>${esc(p.name)}</b> est le point d’équilibre de la frontière qualité/prix : <b>${q}</b> pour ${c}.`
        : `For “${need}${ctx}”, <b>${esc(p.name)}</b> is the sweet spot on the value frontier: <b>${q}</b> for ${c}.`;
    }

    const kindWord = p.kind === 'video' ? (fr ? 'vidéo' : 'video') : 'image';
    const leaderText = p.kind === 'video' ? (fr ? 'notre classement vidéo' : 'our video ranking') : (fr ? 'notre classement image' : 'our image ranking');
    const unitWord = p.kind === 'video' ? 'minute' : 'image';

    if (adv.priority === 'quality') {
      return fr
        ? `Pour « ${need}${ctx} », <b>${esc(p.name)}</b> arrive en tête de ${leaderText} avec <b>${q}</b>, à ${c}. C’est le meilleur choix si le rendu final compte plus que le coût par ${unitWord}.`
        : `For “${need}${ctx}”, <b>${esc(p.name)}</b> tops ${leaderText} with <b>${q}</b>, at ${c}. The best choice when the final output matters more than cost per ${unitWord}.`;
    }
    if (adv.priority === 'budget') {
      return fr
        ? `Pour « ${need}${ctx} », <b>${esc(p.name)}</b> est l’option la moins chère tout en restant sur la frontière qualité/prix : <b>${q}</b> à ${c}.`
        : `For “${need}${ctx}”, <b>${esc(p.name)}</b> is the cheapest option that still sits on the value frontier: <b>${q}</b> at ${c}.`;
    }
    if (adv.priority === 'open' && !(result.meta && result.meta.fallbackOpen)) {
      return fr
        ? `Pour « ${need}${ctx} », <b>${esc(p.name)}</b> est l’unique modèle ${kindWord} open weights de notre sélection : <b>${q}</b> à ${c}.`
        : `For “${need}${ctx}”, <b>${esc(p.name)}</b> is the only open-weight ${kindWord} model in our selection: <b>${q}</b> at ${c}.`;
    }

    let savings = '';
    const altQuality = result.alternatives.find((alt) => alt.key === 'quality');
    if (altQuality && altQuality.point && altQuality.point.cost > p.cost && p.cost > 0) {
      const pct = Math.round((1 - p.cost / altQuality.point.cost) * 100);
      savings = fr
        ? ` Soit environ ${pct} % de moins que <b>${esc(altQuality.point.name)}</b> (${altQuality.point.elo} Elo).`
        : ` That is about ${pct}% less than <b>${esc(altQuality.point.name)}</b> (${altQuality.point.elo} Elo).`;
    }
    return fr
      ? `Pour « ${need}${ctx} », <b>${esc(p.name)}</b> est le meilleur rapport qualité/prix : <b>${q}</b> à ${c}.${savings}`
      : `For “${need}${ctx}”, <b>${esc(p.name)}</b> is the best value: <b>${q}</b> at ${c}.${savings}`;
  }

  function renderAdvisorStep1(T) {
    const adv = state.advisor;
    const examples = T.examples
      .map((ex, i) => `<button type="button" class="advisor-example" data-act="example" data-example="${i}">${esc(ex)}</button>`)
      .join('');
    const error = adv.error === 'empty' ? `<div class="advisor-error" role="alert">${esc(T.errorEmpty)}</div>` : '';
    return `
      <div class="advisor-step">
        <div class="advisor-step-head">
          <span class="advisor-step-num" aria-hidden="true">1</span>
          <div>
            <h3>${esc(T.step1Title)}</h3>
            <p>${esc(T.step1Help)}</p>
          </div>
        </div>
        <form class="advisor-form" id="advisor-form" novalidate>
          <label class="sr-only" for="advisor-input">${esc(T.inputLabel)}</label>
          <textarea id="advisor-input" class="advisor-input" rows="3" placeholder="${esc(T.placeholder)}" spellcheck="false">${esc(adv.text)}</textarea>
          <div class="advisor-form-foot">
            <div class="advisor-examples"><span class="advisor-examples-label">${esc(T.examplesLabel)}</span>${examples}</div>
            <button type="submit" class="btn btn-primary advisor-submit">${esc(T.find)} <span aria-hidden="true">→</span></button>
          </div>
          ${error}
        </form>
      </div>`;
  }

  function renderAdvisorStep2(T) {
    const adv = state.advisor;
    const lang = adv.lang;
    const analysis = adv.analysis || analyzeAdvisorProject(adv.text || '');
    const effective = advisorEffectivePrimary();
    const summaryPills = [];
    let summaryHtml = '';
    if (effective) {
      summaryPills.push(`<span class="advisor-pill">${esc(advisorNeedLabel(effective, lang))}</span>`);
      if (analysis.contexts.ecommerce) summaryPills.push(`<span class="advisor-pill alt">${esc(T.summaryContexts.ecommerce)}</span>`);
      summaryHtml = `<div class="advisor-summary"><b>${esc(T.understood)}</b> ${summaryPills.join(' ')}</div>`;
    } else {
      const altPills = analysis.ranked.slice(0, 3).map((n) => `<span class="advisor-pill alt">${esc(advisorNeedLabel(n, lang))}</span>`).join(' ');
      summaryHtml = `<div class="advisor-summary"><b>${esc(T.needUnknown)}</b> ${altPills}</div>`;
    }

    let needQuestion = '';
    if (!effective) {
      let candidates = analysis.ranked.length ? analysis.ranked.slice(0, 4) : ['video', 'image', 'coding', 'research', 'data', 'design', 'agentic'];
      candidates = candidates.filter((n) => n !== 'text');
      if (!candidates.length) candidates = ['text'];
      const options = candidates
        .map(
          (need) =>
            `<button type="button" class="advisor-opt${adv.confirmedNeed === need ? ' is-selected' : ''}" data-act="need" data-value="${esc(need)}" aria-pressed="${adv.confirmedNeed === need}"><span class="advisor-radio" aria-hidden="true"></span>${esc(advisorNeedLabel(need, lang))}</button>`
        )
        .join('');
      needQuestion = `
        <div class="advisor-q">
          <div class="advisor-q-title"><span>${esc(T.chooseNeed)}</span><span class="advisor-q-hint">${esc(T.chooseNeedHint)}</span></div>
          <div class="advisor-options">${options}</div>
        </div>`;
    }

    const priorityOptions = ADVISOR_PRIORITIES.map((key) => {
      const item = T.priorities[key];
      const selected = adv.priority === key;
      return `<button type="button" class="advisor-priority${selected ? ' is-selected' : ''}" data-act="priority" data-value="${key}" aria-pressed="${selected}"><span class="advisor-radio" aria-hidden="true"></span><span><strong>${esc(item.title)}</strong><small>${esc(item.sub)}</small></span></button>`;
    }).join('');

    let volumeQuestion = '';
    if (effective) {
      const kind = advisorVolumeKind(effective);
      const v = T.volume[kind];
      const options = v.options
        .map((label, i) => {
          const selected = adv.volume === String(i);
          return `<button type="button" class="advisor-opt${selected ? ' is-selected' : ''}" data-act="volume" data-value="${i}" aria-pressed="${selected}"><span class="advisor-radio" aria-hidden="true"></span>${esc(label)}</button>`;
        })
        .join('');
      volumeQuestion = `
        <div class="advisor-q">
          <div class="advisor-q-title"><span>${esc(v.title)}</span><span class="advisor-q-hint">${esc(v.hint)}</span></div>
          <div class="advisor-options">${options}</div>
        </div>`;
    }

    const canRecommend = Boolean(effective && adv.priority);
    return `
      <div class="advisor-step">
        <div class="advisor-step-head">
          <span class="advisor-step-num" aria-hidden="true">2</span>
          <div>
            <h3>${esc(T.step2Title)}</h3>
            ${summaryHtml}
          </div>
        </div>
        ${needQuestion}
        <div class="advisor-q">
          <div class="advisor-q-title"><span>${esc(T.priorityTitle)}</span><span class="advisor-q-hint">${esc(T.priorityHint)}</span></div>
          <div class="advisor-priorities">${priorityOptions}</div>
        </div>
        ${volumeQuestion}
        <div class="advisor-nav">
          <button type="button" class="btn btn-ghost" data-act="edit">${esc(T.back)}</button>
          <div class="advisor-nav-right">
            <button type="button" class="btn btn-primary" data-act="recommend"${canRecommend ? '' : ' disabled'}>${esc(T.recommend)} <span aria-hidden="true">→</span></button>
          </div>
        </div>
      </div>`;
  }

  function renderAdvisorStep3(T) {
    const adv = state.advisor;
    const lang = adv.lang;
    const result = computeAdvisorResult();
    if (!result) {
      return `
        <div class="advisor-step">
          <div class="advisor-error" role="alert">${esc(T.errorEmpty)}</div>
          <div class="advisor-actions"><button type="button" class="btn btn-primary" data-act="restart">${esc(T.btnRestart)}</button></div>
        </div>`;
    }
    const p = result.primary;
    const provider = providers[p.provider];
    const monthly = advisorMonthlyEstimate(p, adv.volume, lang);
    const why = advisorExplanation(result, lang);
    const fallback = result.meta && result.meta.fallbackOpen ? `<div class="advisor-error is-warn" role="note">${esc(T.fallbackOpen)}</div>` : '';

    const alternatives = result.alternatives.length
      ? `<div class="advisor-alts">${result.alternatives
          .map(
            (alt) => `
            <button type="button" class="advisor-alt" data-act="profile" data-id="${esc(alt.point.id)}" title="${esc(T.btnProfile)}">
              <span>
                <small>${esc(advisorAltLabel(alt))}</small>
                <strong>${esc(alt.point.name)}</strong>
                <span class="meta">${esc(advisorQualityText(alt.point, lang))} · ${esc(advisorCostText(alt.point, lang))}</span>
              </span>
              <span class="arrow" aria-hidden="true">↗</span>
            </button>`
          )
          .join('')}</div>`
      : '';

    const addon = result.addon
      ? `<div class="advisor-addon">
          <span><b>${esc(T.addonText)}</b> ${esc(result.addon.point.name)} ${esc(T.forNeed[result.addon.need] || '')} — ${esc(advisorQualityText(result.addon.point, lang))} · ${esc(advisorCostText(result.addon.point, lang))}</span>
          <button type="button" class="btn" data-act="profile" data-id="${esc(result.addon.point.id)}">${esc(T.btnProfile)}</button>
        </div>`
      : '';

    return `
      <div class="advisor-step">
        <div class="advisor-result-head">
          <div>
            <div class="advisor-result-eyebrow">${esc(T.resultEyebrow)}</div>
            <div class="advisor-result-title">
              <h3>${esc(p.name)}</h3>
              <span class="advisor-provider"><span class="pd" style="background:${provider.color}"></span>${esc(provider.name)}</span>
            </div>
            <p class="advisor-role">${esc(p.model && p.model.role ? p.model.role : '')}</p>
          </div>
          <span class="advisor-badge">${esc(T.priorities[adv.priority].title)}</span>
        </div>
        ${fallback}
        <div class="advisor-stats">
          <div class="advisor-stat"><small>${esc(T.stats.quality)}</small><b>${esc(advisorQualityText(p, lang))}</b><span>${esc(advisorQualitySource(p, lang))}</span></div>
          <div class="advisor-stat"><small>${esc(T.stats.price)}</small><b>${esc(advisorCostText(p, lang))}</b><span>${esc(advisorPriceSource(p, lang))}</span></div>
          <div class="advisor-stat"><small>${esc(T.stats.monthly)}</small><b>${esc(monthly.value)}</b><span>${esc(monthly.sub)}</span></div>
        </div>
        <p class="advisor-why">${why}</p>
        ${alternatives}
        ${addon}
        <div class="advisor-actions">
          <button type="button" class="btn btn-primary" data-act="show" data-id="${esc(p.id)}">${esc(T.btnShowChart)}</button>
          <button type="button" class="btn" data-act="profile" data-id="${esc(p.id)}">${esc(T.btnProfile)}</button>
          <span class="spacer"></span>
          <button type="button" class="btn btn-ghost" data-act="edit">${esc(T.btnEdit)}</button>
          <button type="button" class="btn btn-ghost" data-act="restart">${esc(T.btnRestart)}</button>
        </div>
        <p class="advisor-disclaimer">${esc(T.disclaimer)}</p>
      </div>`;
  }

  function advisorStoreLang(lang) {
    try {
      window.localStorage.setItem('benchmark-advisor-lang', lang);
    } catch (error) {
      // localStorage may be unavailable (private mode, file:// restrictions).
    }
  }

  function renderAdvisor() {
    const adv = state.advisor;
    if (!els.advisorBody) return;
    const T = advisorT(adv.lang);
    els.advisorKicker.textContent = T.kicker;
    els.advisorTitle.textContent = T.title;
    els.advisorSub.textContent = T.sub;
    els.advisorFootnote.textContent = T.footnote;
    els.advisorLang.querySelectorAll('[data-lang]').forEach((btn) => {
      const on = btn.dataset.lang === adv.lang;
      btn.classList.toggle('is-active', on);
      btn.setAttribute('aria-pressed', String(on));
    });
    const stepNum = adv.step === 'describe' ? 1 : adv.step === 'refine' ? 2 : 3;
    els.advisorProgress.querySelectorAll('[data-step]').forEach((el) => {
      const n = Number(el.dataset.step);
      el.classList.toggle('is-active', n === stepNum);
      el.classList.toggle('is-done', n < stepNum);
    });

    if (adv.step === 'describe') els.advisorBody.innerHTML = renderAdvisorStep1(T);
    else if (adv.step === 'refine') els.advisorBody.innerHTML = renderAdvisorStep2(T);
    else els.advisorBody.innerHTML = renderAdvisorStep3(T);
  }

  function advisorAnalyze() {
    const adv = state.advisor;
    const text = String(adv.text || '').trim();
    if (text.length < 3) {
      adv.error = 'empty';
      renderAdvisor();
      const input = $('advisor-input');
      if (input) input.focus();
      return;
    }
    const detected = advisorDetectLanguage(text);
    if (detected && detected !== adv.lang) {
      adv.lang = detected;
      advisorStoreLang(detected);
    }
    adv.analysis = analyzeAdvisorProject(text);
    adv.confirmedNeed = null;
    adv.priority = null;
    adv.volume = 'unknown';
    adv.error = null;
    adv.step = 'refine';
    renderAdvisor();
  }

  function advisorScrollToCard() {
    if (!els.advisorSection) return;
    els.advisorSection.scrollIntoView({ behavior: REDUCED_MOTION ? 'auto' : 'smooth', block: 'start' });
  }

  function advisorHandleClick(event) {
    const btn = event.target.closest ? event.target.closest('[data-act]') : null;
    if (!btn) return;
    const adv = state.advisor;
    const act = btn.dataset.act;
    const T = advisorT(adv.lang);

    if (act === 'example') {
      const index = Number(btn.dataset.example);
      if (Number.isInteger(index) && T.examples[index]) {
        adv.text = T.examples[index];
        advisorAnalyze();
      }
    } else if (act === 'need') {
      adv.confirmedNeed = btn.dataset.value || null;
      adv.volume = 'unknown';
      renderAdvisor();
    } else if (act === 'priority') {
      adv.priority = btn.dataset.value || null;
      renderAdvisor();
    } else if (act === 'volume') {
      adv.volume = btn.dataset.value || 'unknown';
      renderAdvisor();
    } else if (act === 'recommend') {
      if (advisorEffectivePrimary() && adv.priority) {
        adv.step = 'result';
        adv.error = null;
        renderAdvisor();
        window.requestAnimationFrame(advisorScrollToCard);
      }
    } else if (act === 'edit') {
      adv.step = adv.step === 'result' ? 'refine' : 'describe';
      adv.error = null;
      renderAdvisor();
      if (adv.step === 'describe') {
        const input = $('advisor-input');
        if (input) input.focus({ preventScroll: true });
      }
    } else if (act === 'restart') {
      adv.step = 'describe';
      adv.text = '';
      adv.analysis = null;
      adv.confirmedNeed = null;
      adv.priority = null;
      adv.volume = 'unknown';
      adv.error = null;
      renderAdvisor();
      const input = $('advisor-input');
      if (input) input.focus({ preventScroll: true });
    } else if (act === 'profile') {
      const model = MODEL_BY_ID.get(btn.dataset.id);
      if (model) openModelDialog(model.id, btn);
    } else if (act === 'show') {
      const model = MODEL_BY_ID.get(btn.dataset.id);
      if (!model) return;
      if (model.kind === 'llm') showModelOnChart(model);
      else showModelInMedia(model);
    }
  }

  function initAdvisor() {
    els.advisorSection = $('advisor');
    els.advisorKicker = $('advisor-kicker');
    els.advisorTitle = $('advisor-title');
    els.advisorSub = $('advisor-sub');
    els.advisorFootnote = $('advisor-footnote');
    els.advisorLang = $('advisor-lang');
    els.advisorCard = $('advisor-card');
    els.advisorProgress = $('advisor-progress');
    els.advisorBody = $('advisor-body');

    let stored = null;
    try {
      stored = window.localStorage.getItem('benchmark-advisor-lang');
    } catch (error) {
      stored = null;
    }
    const browserLang = String(navigator.language || 'en').toLowerCase();
    state.advisor.lang = stored === 'fr' || stored === 'en' ? stored : browserLang.startsWith('fr') ? 'fr' : 'en';

    els.advisorLang.addEventListener('click', (event) => {
      const btn = event.target.closest('[data-lang]');
      if (!btn) return;
      const lang = btn.dataset.lang;
      if (lang !== 'fr' && lang !== 'en') return;
      if (lang === state.advisor.lang) return;
      state.advisor.lang = lang;
      advisorStoreLang(lang);
      renderAdvisor();
    });

    els.advisorBody.addEventListener('input', (event) => {
      if (event.target && event.target.id === 'advisor-input') {
        state.advisor.text = event.target.value;
        if (state.advisor.error === 'empty') state.advisor.error = null;
      }
    });

    els.advisorBody.addEventListener('submit', (event) => {
      if (event.target && event.target.id === 'advisor-form') {
        event.preventDefault();
        advisorAnalyze();
      }
    });

    els.advisorBody.addEventListener('keydown', (event) => {
      if (event.target && event.target.id === 'advisor-input' && event.key === 'Enter' && (event.ctrlKey || event.metaKey)) {
        event.preventDefault();
        advisorAnalyze();
      }
    });

    els.advisorBody.addEventListener('click', advisorHandleClick);
    renderAdvisor();
  }

  /* ======================================================================
     Live sync — automatic updates when scores change
     ====================================================================== */

  function renderControlCounts() {
    const pairs = [
      ['dir-count-all', meta.counts.total],
      ['dir-count-llm', meta.counts.llms],
      ['dir-count-media', meta.counts.media],
      ['dir-count-open', meta.counts.openLlms],
      ['media-count-image', meta.counts.images],
      ['media-count-video', meta.counts.videos],
    ];
    for (const [id, value] of pairs) {
      const el = $(id);
      if (el) el.textContent = String(value);
    }
  }

  let toastTimer = null;
  function showToast(message, timeout = 5200) {
    if (!els.toast) return;
    els.toast.textContent = message;
    els.toast.classList.add('is-visible');
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => els.toast.classList.remove('is-visible'), timeout);
  }

  /**
   * Swap the in-memory dataset for a freshly fetched data.json without
   * reloading the tab. User choices (filters, highlighted model, open tab)
   * are preserved wherever they still make sense.
   */
  function isUsableDataset(data) {
    return Boolean(
      data &&
        data.meta &&
        data.meta.dataHash &&
        data.meta.counts &&
        data.providers &&
        data.categories &&
        Array.isArray(data.models)
    );
  }

  function applyLiveData(nextData) {
    if (!isUsableDataset(nextData)) return false;
    if (!DATA || !DATA.meta || nextData.meta.dataHash === DATA.meta.dataHash) return false;

    const previousProviders = new Set(PROVIDER_IDS);
    const hiddenProviders = new Set(PROVIDER_IDS.filter((pid) => !state.activeProviders.has(pid)));
    const dialogWasOpen = Boolean(els.dialog && els.dialog.open);
    if (dialogWasOpen) closeDialog();
    if (scatterCtx.main && scatterCtx.main.hideTip) scatterCtx.main.hideTip();
    if (scatterCtx.media && scatterCtx.media.hideTip) scatterCtx.media.hideTip();

    setData(nextData);

    // Keep filter state valid for the new dataset.
    if (!CATEGORY_BY_ID[state.category]) state.category = 'overall';
    if (!MEDIA_CONFIG[state.mediaMode]) state.mediaMode = 'image';
    if (!['all', 'open', 'proprietary'].includes(state.modelFilter)) state.modelFilter = 'all';
    if (!['all', 'llm', 'media', 'open'].includes(state.dirFilter)) state.dirFilter = 'all';

    // Keep hidden labs hidden; any newly introduced lab starts visible.
    const nextActive = new Set();
    for (const pid of PROVIDER_IDS) {
      if (!previousProviders.has(pid) || !hiddenProviders.has(pid)) nextActive.add(pid);
    }
    state.activeProviders = nextActive;

    if (state.selected && !MODEL_BY_ID.has(state.selected)) state.selected = null;
    if (state.mediaSelected && !MODEL_BY_ID.has(state.mediaSelected)) state.mediaSelected = null;

    // Rebuild every data-driven part of the page.
    renderControlCounts();
    renderHeaderMeta();
    renderLegend();
    renderCategoryChips();
    renderWeights();
    renderStaticSources();
    syncDirControls();
    renderDirectory();
    renderMain();
    renderMedia();
    if (els.advisorBody) renderAdvisor();
    els.insights.setAttribute('aria-label', `Best picks for ${state.category === 'overall' ? 'all domains' : CATEGORY_BY_ID[state.category].label}`);

    const releaseLabel = formatRelease(meta.livebenchRelease);
    showToast(`Live update applied · ${meta.counts.rankedLlms} LLMs ranked · LiveBench ${releaseLabel}`, 5600);
    return true;
  }

  async function checkForLiveUpdate() {
    if (state.checkingLive) return false;
    if (!/^https?:$/.test(window.location.protocol)) return false;
    if (!window.fetch || !DATA || !DATA.meta || !DATA.meta.dataHash) return false;
    state.checkingLive = true;
    try {
      const stamp = Date.now();
      const versionRes = await window.fetch(`version.json?ts=${stamp}`, { cache: 'no-store' });
      if (!versionRes.ok) return false;
      const version = await versionRes.json();
      if (!version || !version.dataHash || version.dataHash === DATA.meta.dataHash) return false;

      const dataRes = await window.fetch(`data.json?ts=${stamp}`, { cache: 'no-store' });
      if (!dataRes.ok) return false;
      const nextData = await dataRes.json();
      if (!isUsableDataset(nextData)) return false;
      if (nextData.meta.dataHash === DATA.meta.dataHash) return false;

      const applied = applyLiveData(nextData);
      if (applied) {
        // Guard against a second tab/update landing while we were swapping.
        document.dispatchEvent(new CustomEvent('benchmark:live-updated', { detail: { dataHash: nextData.meta.dataHash } }));
      }
      return applied;
    } catch (error) {
      // Offline, blocked by a host without version.json, or transient network
      // error: keep showing the current snapshot and try again on the next poll.
      return false;
    } finally {
      state.checkingLive = false;
    }
  }

  function startLiveUpdates() {
    window.BENCHMARK_LIVE = {
      checkNow: () => checkForLiveUpdate(),
      getDataHash: () => (DATA && DATA.meta ? DATA.meta.dataHash : null),
      pollMs: LIVE_POLL_MS,
    };
    // Local file:// previews have no server to poll; hosted pages sync live.
    if (!/^https?:$/.test(window.location.protocol)) return;

    window.setInterval(() => {
      if (!document.hidden) checkForLiveUpdate();
    }, LIVE_POLL_MS);
    document.addEventListener('visibilitychange', () => {
      if (!document.hidden) checkForLiveUpdate();
    });
    window.addEventListener('online', () => checkForLiveUpdate());
    window.addEventListener('pageshow', (event) => {
      if (event.persisted) checkForLiveUpdate();
    });
    // Catch a stale cached HTML/data.js shortly after the first paint.
    window.setTimeout(() => checkForLiveUpdate(), 2500);
  }

  /* ======================================================================
     Events
     ====================================================================== */

  function bindEvents() {
    // Category chips (delegated; the media link is a plain anchor).
    els.chips.addEventListener('click', (event) => {
      const btn = event.target.closest('[data-cat]');
      if (!btn) return;
      setMainCategory(btn.dataset.cat);
    });

    // Model type filter
    els.modelFilter.addEventListener('click', (event) => {
      const btn = event.target.closest('[data-filter]');
      if (!btn) return;
      if (state.modelFilter === btn.dataset.filter) return;
      state.modelFilter = btn.dataset.filter;
      renderMain();
    });

    // Provider legend toggles
    els.legend.addEventListener('click', (event) => {
      const btn = event.target.closest('[data-provider]');
      if (!btn) return;
      const pid = btn.dataset.provider;
      if (state.activeProviders.has(pid)) state.activeProviders.delete(pid);
      else state.activeProviders.add(pid);
      renderMain();
    });

    // Highlight select
    els.select.addEventListener('change', () => {
      state.selected = els.select.value || null;
      if (scatterCtx.main && scatterCtx.main.hideTip) scatterCtx.main.hideTip();
      renderMain();
    });

    // Clear selection
    els.clearBtn.addEventListener('click', () => {
      state.selected = null;
      renderMain();
    });

    // Cost rows
    els.costRows.addEventListener('click', (event) => {
      const row = event.target.closest('[data-model-id]');
      if (!row) return;
      toggleMainSelection(row.dataset.modelId);
    });

    // Insight cards
    els.insights.addEventListener('click', (event) => {
      const card = event.target.closest('[data-model-id]');
      if (!card) return;
      toggleMainSelection(card.dataset.modelId);
    });

    // Media tabs
    els.mediaTabs.addEventListener('click', (event) => {
      const btn = event.target.closest('[data-media]');
      if (!btn) return;
      setMediaMode(btn.dataset.media);
    });

    // Media rows
    els.mediaRows.addEventListener('click', (event) => {
      const row = event.target.closest('[data-model-id]');
      if (!row) return;
      toggleMediaSelection(row.dataset.modelId);
    });

    // Directory search
    els.dirSearch.addEventListener('input', () => {
      state.dirQuery = els.dirSearch.value;
      renderDirectory();
    });

    // Directory type chips
    els.dirFilter.addEventListener('click', (event) => {
      const btn = event.target.closest('[data-type]');
      if (!btn) return;
      if (state.dirFilter === btn.dataset.type) return;
      state.dirFilter = btn.dataset.type;
      syncDirControls();
      renderDirectory();
    });

    // Directory chips open the profile dialog
    els.dirRows.addEventListener('click', (event) => {
      const chip = event.target.closest('.mchip[data-model-id]');
      if (!chip) return;
      openModelDialog(chip.dataset.modelId, chip);
    });

    els.dirReset.addEventListener('click', resetDirectory);

    // Dialog actions
    els.modalCard.addEventListener('click', (event) => {
      const btn = event.target.closest('[data-action]');
      if (!btn) return;
      const action = btn.dataset.action;
      const model = MODEL_BY_ID.get(btn.dataset.id);
      if (action === 'close') {
        closeDialog();
      } else if (action === 'show-chart' && model) {
        showModelOnChart(model);
      } else if (action === 'show-media' && model) {
        showModelInMedia(model);
      } else if (action === 'show-directory' && model) {
        closeDialog();
        renderDirectory();
        const target = $('models');
        if (target) target.scrollIntoView({ behavior: REDUCED_MOTION ? 'auto' : 'smooth', block: 'start' });
        window.setTimeout(() => {
          const chip = els.dirRows.querySelector(`.mchip[data-model-id="${CSS.escape(model.id)}"]`);
          if (chip) chip.focus({ preventScroll: true });
        }, REDUCED_MOTION ? 40 : 380);
      }
    });

    els.dialog.addEventListener('close', () => {
      document.body.classList.remove('modal-open');
      const last = state.lastFocus;
      state.lastFocus = null;
      if (last && typeof last.focus === 'function' && document.contains(last)) {
        last.focus({ preventScroll: true });
      }
    });

    els.dialog.addEventListener('click', (event) => {
      if (event.target === els.dialog) closeDialog();
    });

    // Mobile menu
    els.burger.addEventListener('click', () => {
      const open = els.mobileMenu.hidden;
      els.mobileMenu.hidden = !open;
      els.burger.setAttribute('aria-expanded', String(open));
      els.burger.setAttribute('aria-label', open ? 'Close section menu' : 'Open section menu');
    });

    els.mobileMenu.addEventListener('click', (event) => {
      if (event.target.closest('a')) closeMobileMenu();
    });

    document.addEventListener('click', (event) => {
      if (!els.mobileMenu.hidden && !event.target.closest('.nav')) closeMobileMenu();
    });

    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && !els.mobileMenu.hidden) closeMobileMenu();
    });

    // Resize: redraw charts at their new pixel width.
    let resizeTimer = null;
    window.addEventListener('resize', () => {
      window.clearTimeout(resizeTimer);
      resizeTimer = window.setTimeout(() => {
        if (scatterCtx.main && scatterCtx.main.hideTip) scatterCtx.main.hideTip();
        if (scatterCtx.media && scatterCtx.media.hideTip) scatterCtx.media.hideTip();
        renderMain();
        renderMedia();
      }, 120);
    });
  }

  function closeMobileMenu() {
    if (!els.mobileMenu.hidden) {
      els.mobileMenu.hidden = true;
      els.burger.setAttribute('aria-expanded', 'false');
      els.burger.setAttribute('aria-label', 'Open section menu');
    }
  }

  function setupNavHighlight() {
    const ids = ['insights', 'advisor', 'media', 'models', 'methodology'];
    const links = [...document.querySelectorAll('.nav-links a[data-nav]')];
    let current = 'insights';
    let ticking = false;

    const update = () => {
      ticking = false;
      const marker = window.scrollY + Math.min(window.innerHeight * 0.32, 170);
      let next = 'insights';
      for (const id of ids) {
        const el = $(id);
        if (el && el.getBoundingClientRect().top + window.scrollY <= marker) next = id;
      }
      // If we're at the very bottom, highlight the last section.
      if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2) next = 'methodology';
      if (next !== current) {
        current = next;
        links.forEach((a) => a.classList.toggle('is-active', a.dataset.nav === current));
      }
    };

    window.addEventListener('scroll', () => {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(update);
    }, { passive: true });
    update();
  }

  /* ======================================================================
     Init
     ====================================================================== */

  function init() {
    // Cache elements
    els.legend = $('provider-legend');
    els.chips = $('category-chips');
    els.modelFilter = $('model-filter');
    els.chartTitle = $('chart-title');
    els.chartSub = $('chart-sub');
    els.chartWrap = $('chart-wrap');
    els.chartHost = $('chart-host');
    els.chartTip = $('chart-tip');
    els.chartMeta = $('chart-meta');
    els.clearBtn = $('clear-selection');
    els.chartSource = $('chart-source');
    els.costTitle = $('cost-title');
    els.costSub = $('cost-sub');
    els.select = $('highlight-select');
    els.costRows = $('cost-rows');
    els.insights = $('insights-grid');
    els.pendingNote = $('pending-note');

    els.mediaTabs = $('media-tabs');
    els.mediaMetric = $('media-metric');
    els.mediaChartTitle = $('media-chart-title');
    els.mediaChartSub = $('media-chart-sub');
    els.mediaChartWrap = $('media-chart-wrap');
    els.mediaHost = $('media-host');
    els.mediaTip = $('media-tip');
    els.mediaRankTitle = $('media-rank-title');
    els.mediaRankSub = $('media-rank-sub');
    els.mediaColLabel = $('media-col-label');
    els.mediaRows = $('media-rows');
    els.mediaPick = $('media-pick');
    els.mediaLegend = $('media-legend');
    els.mediaSource = $('media-source');

    els.dirSearch = $('dir-search');
    els.dirFilter = $('dir-filter');
    els.dirRows = $('dir-rows');
    els.dirEmpty = $('dir-empty');
    els.dirShowing = $('dir-showing');
    els.dirReset = $('dir-reset');

    els.dialog = $('model-dialog');
    els.modalCard = $('modal-card');
    els.toast = $('toast');

    els.navUpdated = $('nav-updated');
    els.mobileUpdated = $('mobile-updated');
    els.statTotal = $('stat-total');
    els.statLabs = $('stat-labs');
    els.statDomains = $('stat-domains');
    els.buildStamp = $('build-stamp');
    els.buildDetail = $('build-detail');
    els.sourceRows = $('source-rows');
    els.footerSources = $('footer-sources');
    els.weights = $('weights-list');
    els.pendingNote = $('pending-note');

    els.burger = $('nav-burger');
    els.mobileMenu = $('mobile-menu');

    // Static renders
    renderControlCounts();
    renderHeaderMeta();
    renderLegend();
    renderCategoryChips();
    renderWeights();
    renderStaticSources();
    renderDirectory();
    syncDirControls();

    // Scatter contexts and wiring
    scatterCtx.main = {
      host: els.chartHost,
      wrap: els.chartWrap,
      tip: els.chartTip,
      pointsById: new Map(),
      tipHtml: mainTipHtml,
      onToggle: (id) => toggleMainSelection(id, true),
      hideTip: null,
    };
    scatterCtx.media = {
      host: els.mediaHost,
      wrap: els.mediaChartWrap,
      tip: els.mediaTip,
      pointsById: new Map(),
      cfg: MEDIA_CONFIG.image,
      tipHtml: mediaTipHtml,
      onToggle: (id) => toggleMediaSelection(id, true),
      hideTip: null,
    };
    wireScatter(scatterCtx.main);
    wireScatter(scatterCtx.media);

    bindEvents();
    setupNavHighlight();

    // First paints
    renderMain();
    renderMedia();
    initAdvisor();
    els.insights.setAttribute('aria-label', 'Best picks for all domains');

    // Live sync: when hosted online, poll version.json and hot-swap data.json.
    startLiveUpdates();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init, { once: true });
  } else {
    init();
  }
})();
