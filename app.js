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
    const ids = ['insights', 'media', 'models', 'methodology'];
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
