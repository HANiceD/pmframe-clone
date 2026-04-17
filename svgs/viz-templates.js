/**
 * SVG Visualization Templates for Product Design Frameworks
 * 10 template types, parameterized by labels + category colors.
 *
 * Usage: renderViz(type, labels, colors)
 *   type   — 'flow'|'cycle'|'matrix'|'funnel'|'pyramid'|'diamond'|'tree'|'canvas'|'venn'|'timeline'
 *   labels — string[] extracted from framework steps
 *   colors — { bg, text, border } from catColors
 */

function renderViz(type, labels, colors) {
  const fn = vizTemplates[type] || vizTemplates.flow;
  return fn(labels, colors);
}

function _t(s, max) {
  if (!s) return '';
  // Strip leading English word + colon pattern like "Empathize：" → keep Chinese part
  s = s.replace(/^[A-Za-z\s]+[：:]/, '').trim();
  // Also strip leading Chinese + English mixed like "共情 Empathize：深入理解用户" → "深入理解用户"
  // But for labels we want short text, so just take first N chars
  const cleaned = s.replace(/^.*?[：:]\s*/, '');
  const src = cleaned.length < s.length ? cleaned : s;
  max = max || 8;
  return src.length > max ? src.substring(0, max) + '…' : src;
}

function _labelFromStep(step, max) {
  // "共情 Empathize：深入理解用户" → "共情"
  // "确定用户角色与场景" → "确定用户角色"
  const m = step.match(/^(.+?)\s+[A-Za-z]/);
  if (m) return _t(m[1], max || 6);
  const m2 = step.match(/^(.+?)[：:]/);
  if (m2) return _t(m2[1], max || 6);
  return _t(step, max || 6);
}

const vizTemplates = {

  // ─── FLOW: linear boxes with arrows ───
  flow(labels, c) {
    const n = Math.min(labels.length, 6);
    const items = labels.slice(0, n);
    const w = 440, h = 200;
    const boxW = 60, boxH = 36, gap = (w - 40 - n * boxW) / (n - 1 || 1);
    let svg = `<svg viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg">`;
    items.forEach((l, i) => {
      const x = 20 + i * (boxW + gap);
      const y = (h - boxH) / 2;
      svg += `<rect x="${x}" y="${y}" width="${boxW}" height="${boxH}" rx="6" fill="${c.bg}" stroke="${c.border}" stroke-width="1.5"/>`;
      svg += `<text x="${x + boxW / 2}" y="${y + boxH / 2 + 1}" text-anchor="middle" dominant-baseline="central" font-family="'DM Sans',sans-serif" font-size="11" fill="${c.text}" font-weight="500">${_labelFromStep(l)}</text>`;
      if (i < n - 1) {
        const ax = x + boxW + 4;
        const ay = h / 2;
        const aw = gap - 8;
        svg += `<line x1="${ax}" y1="${ay}" x2="${ax + aw}" y2="${ay}" stroke="${c.border}" stroke-width="1.5" marker-end="url(#arrow-${i})"/>`;
        svg += `<defs><marker id="arrow-${i}" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6" fill="none" stroke="${c.border}" stroke-width="1"/></marker></defs>`;
      }
    });
    svg += '</svg>';
    return svg;
  },

  // ─── CYCLE: circular loop ───
  cycle(labels, c) {
    const n = Math.min(labels.length, 6);
    const items = labels.slice(0, n);
    const cx = 220, cy = 105, r = 72;
    let svg = `<svg viewBox="0 0 440 210" xmlns="http://www.w3.org/2000/svg">`;
    // arc
    svg += `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${c.bg}" stroke-width="16" opacity="0.6"/>`;
    // nodes
    items.forEach((l, i) => {
      const angle = -Math.PI / 2 + (2 * Math.PI * i) / n;
      const nx = cx + r * Math.cos(angle);
      const ny = cy + r * Math.sin(angle);
      svg += `<circle cx="${nx}" cy="${ny}" r="18" fill="${c.bg}" stroke="${c.border}" stroke-width="1.5"/>`;
      svg += `<text x="${nx}" y="${ny + 1}" text-anchor="middle" dominant-baseline="central" font-family="'DM Sans',sans-serif" font-size="9" fill="${c.text}" font-weight="500">${_labelFromStep(l, 5)}</text>`;
      // small arrow between nodes
      if (n > 1) {
        const nextAngle = -Math.PI / 2 + (2 * Math.PI * ((i + 1) % n)) / n;
        const midAngle = (angle + nextAngle + (nextAngle < angle ? 2 * Math.PI : 0)) / 2;
        const mx = cx + (r + 1) * Math.cos(midAngle);
        const my = cy + (r + 1) * Math.sin(midAngle);
        const arrowAngle = midAngle + Math.PI / 2;
        const dx = 4 * Math.cos(arrowAngle);
        const dy = 4 * Math.sin(arrowAngle);
        svg += `<path d="M${mx - dx},${my - dy} L${mx + dx},${my + dy}" stroke="${c.border}" stroke-width="1.5"/>`;
      }
    });
    svg += '</svg>';
    return svg;
  },

  // ─── MATRIX: 2x2 quadrant grid ───
  matrix(labels, c) {
    const items = labels.slice(0, 4);
    while (items.length < 4) items.push('');
    const w = 440, h = 210;
    const ox = 80, oy = 15, gw = 300, gh = 180;
    let svg = `<svg viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg">`;
    // axes
    svg += `<line x1="${ox}" y1="${oy}" x2="${ox}" y2="${oy + gh}" stroke="${c.border}" stroke-width="1.5"/>`;
    svg += `<line x1="${ox}" y1="${oy + gh / 2}" x2="${ox + gw}" y2="${oy + gh / 2}" stroke="${c.border}" stroke-width="1.5"/>`;
    // quadrants
    const positions = [
      [ox + gw * 0.25, oy + gh * 0.25],
      [ox + gw * 0.75, oy + gh * 0.25],
      [ox + gw * 0.25, oy + gh * 0.75],
      [ox + gw * 0.75, oy + gh * 0.75],
    ];
    positions.forEach(([px, py], i) => {
      if (!items[i]) return;
      svg += `<rect x="${px - 45}" y="${py - 16}" width="90" height="32" rx="6" fill="${c.bg}" stroke="${c.border}" stroke-width="1"/>`;
      svg += `<text x="${px}" y="${py + 1}" text-anchor="middle" dominant-baseline="central" font-family="'DM Sans',sans-serif" font-size="11" fill="${c.text}" font-weight="500">${_labelFromStep(items[i], 6)}</text>`;
    });
    svg += '</svg>';
    return svg;
  },

  // ─── FUNNEL: tapered sections ───
  funnel(labels, c) {
    const n = Math.min(labels.length, 6);
    const items = labels.slice(0, n);
    const w = 440, h = 210;
    const topW = 340, bottomW = 80;
    const totalH = h - 30;
    const segH = totalH / n;
    let svg = `<svg viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg">`;
    items.forEach((l, i) => {
      const tw = topW - (topW - bottomW) * (i / n);
      const bw = topW - (topW - bottomW) * ((i + 1) / n);
      const y = 15 + i * segH;
      const tx1 = (w - tw) / 2, tx2 = (w + tw) / 2;
      const bx1 = (w - bw) / 2, bx2 = (w + bw) / 2;
      const opacity = 0.4 + 0.6 * (1 - i / n);
      svg += `<path d="M${tx1},${y} L${tx2},${y} L${bx2},${y + segH} L${bx1},${y + segH} Z" fill="${c.bg}" stroke="${c.border}" stroke-width="1" opacity="${opacity}"/>`;
      svg += `<text x="${w / 2}" y="${y + segH / 2 + 1}" text-anchor="middle" dominant-baseline="central" font-family="'DM Sans',sans-serif" font-size="11" fill="${c.text}" font-weight="500">${_labelFromStep(l, 7)}</text>`;
    });
    svg += '</svg>';
    return svg;
  },

  // ─── PYRAMID: stacked triangular layers ───
  pyramid(labels, c) {
    const n = Math.min(labels.length, 5);
    const items = labels.slice(0, n);
    const w = 440, h = 210;
    const totalH = h - 20;
    const segH = totalH / n;
    const topW = 60, bottomW = 360;
    let svg = `<svg viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg">`;
    items.forEach((l, i) => {
      const tw = topW + (bottomW - topW) * (i / n);
      const bw = topW + (bottomW - topW) * ((i + 1) / n);
      const y = 10 + i * segH;
      const tx1 = (w - tw) / 2, tx2 = (w + tw) / 2;
      const bx1 = (w - bw) / 2, bx2 = (w + bw) / 2;
      svg += `<path d="M${tx1},${y} L${tx2},${y} L${bx2},${y + segH} L${bx1},${y + segH} Z" fill="${c.bg}" stroke="${c.border}" stroke-width="1"/>`;
      svg += `<text x="${w / 2}" y="${y + segH / 2 + 1}" text-anchor="middle" dominant-baseline="central" font-family="'DM Sans',sans-serif" font-size="11" fill="${c.text}" font-weight="500">${_labelFromStep(l, 6)}</text>`;
    });
    svg += '</svg>';
    return svg;
  },

  // ─── DIAMOND: diverge → converge ───
  diamond(labels, c) {
    const n = Math.min(labels.length, 4);
    const items = labels.slice(0, n);
    const w = 440, h = 210;
    const cx = w / 2, cy = h / 2;
    const dw = 160, dh = 80;
    let svg = `<svg viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg">`;
    // Left diamond
    svg += `<path d="M${cx - dw},${cy} L${cx - dw / 2},${cy - dh} L${cx},${cy} L${cx - dw / 2},${cy + dh} Z" fill="${c.bg}" stroke="${c.border}" stroke-width="1.5" opacity="0.7"/>`;
    // Right diamond
    svg += `<path d="M${cx},${cy} L${cx + dw / 2},${cy - dh} L${cx + dw},${cy} L${cx + dw / 2},${cy + dh} Z" fill="${c.bg}" stroke="${c.border}" stroke-width="1.5" opacity="0.5"/>`;
    // Labels at key points
    const pts = [
      [cx - dw, cy], [cx, cy - 8], [cx, cy + 14], [cx + dw, cy]
    ];
    items.forEach((l, i) => {
      if (i >= pts.length) return;
      const [px, py] = pts[i];
      svg += `<text x="${px}" y="${py}" text-anchor="middle" dominant-baseline="central" font-family="'DM Sans',sans-serif" font-size="10" fill="${c.text}" font-weight="500">${_labelFromStep(l, 6)}</text>`;
    });
    svg += '</svg>';
    return svg;
  },

  // ─── TREE: branching hierarchy ───
  tree(labels, c) {
    const n = Math.min(labels.length, 5);
    const items = labels.slice(0, n);
    const w = 440, h = 210;
    let svg = `<svg viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg">`;
    // Root
    const rx = w / 2, ry = 30;
    svg += `<rect x="${rx - 40}" y="${ry - 14}" width="80" height="28" rx="6" fill="${c.bg}" stroke="${c.border}" stroke-width="1.5"/>`;
    svg += `<text x="${rx}" y="${ry + 1}" text-anchor="middle" dominant-baseline="central" font-family="'DM Sans',sans-serif" font-size="11" fill="${c.text}" font-weight="500">${_labelFromStep(items[0], 5)}</text>`;
    // Children
    const children = items.slice(1);
    const cn = children.length;
    if (cn > 0) {
      const childY = 100;
      const spacing = Math.min(100, (w - 80) / cn);
      const startX = w / 2 - (cn - 1) * spacing / 2;
      children.forEach((l, i) => {
        const cx = startX + i * spacing;
        // connector line
        svg += `<line x1="${rx}" y1="${ry + 14}" x2="${cx}" y2="${childY - 14}" stroke="${c.border}" stroke-width="1"/>`;
        svg += `<rect x="${cx - 36}" y="${childY - 14}" width="72" height="28" rx="6" fill="${c.bg}" stroke="${c.border}" stroke-width="1"/>`;
        svg += `<text x="${cx}" y="${childY + 1}" text-anchor="middle" dominant-baseline="central" font-family="'DM Sans',sans-serif" font-size="10" fill="${c.text}" font-weight="500">${_labelFromStep(l, 6)}</text>`;
        // Grand-children hint (small circles)
        if (cn <= 3) {
          svg += `<line x1="${cx}" y1="${childY + 14}" x2="${cx - 16}" y2="${childY + 50}" stroke="${c.border}" stroke-width="0.8" opacity="0.5"/>`;
          svg += `<line x1="${cx}" y1="${childY + 14}" x2="${cx + 16}" y2="${childY + 50}" stroke="${c.border}" stroke-width="0.8" opacity="0.5"/>`;
          svg += `<circle cx="${cx - 16}" cy="${childY + 54}" r="4" fill="${c.bg}" stroke="${c.border}" stroke-width="0.8" opacity="0.5"/>`;
          svg += `<circle cx="${cx + 16}" cy="${childY + 54}" r="4" fill="${c.bg}" stroke="${c.border}" stroke-width="0.8" opacity="0.5"/>`;
        }
      });
    }
    svg += '</svg>';
    return svg;
  },

  // ─── CANVAS: multi-section grid layout ───
  canvas(labels, c) {
    const n = Math.min(labels.length, 6);
    const items = labels.slice(0, n);
    const w = 440, h = 210;
    const pad = 12;
    const cols = n <= 3 ? n : Math.ceil(n / 2);
    const rows = n <= 3 ? 1 : 2;
    const cellW = (w - pad * (cols + 1)) / cols;
    const cellH = (h - pad * (rows + 1)) / rows;
    let svg = `<svg viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg">`;
    // Border
    svg += `<rect x="4" y="4" width="${w - 8}" height="${h - 8}" rx="8" fill="none" stroke="${c.border}" stroke-width="1.5"/>`;
    items.forEach((l, i) => {
      const col = i % cols;
      const row = Math.floor(i / cols);
      const x = pad + col * (cellW + pad);
      const y = pad + row * (cellH + pad);
      svg += `<rect x="${x}" y="${y}" width="${cellW}" height="${cellH}" rx="4" fill="${c.bg}" opacity="0.5"/>`;
      svg += `<text x="${x + cellW / 2}" y="${y + cellH / 2 + 1}" text-anchor="middle" dominant-baseline="central" font-family="'DM Sans',sans-serif" font-size="10" fill="${c.text}" font-weight="500">${_labelFromStep(l, 8)}</text>`;
    });
    svg += '</svg>';
    return svg;
  },

  // ─── VENN: overlapping circles ───
  venn(labels, c) {
    const n = Math.min(labels.length, 3);
    const items = labels.slice(0, n);
    const w = 440, h = 210;
    const cy = h / 2;
    const r = 56;
    let svg = `<svg viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg">`;
    if (n === 1) {
      svg += `<circle cx="${w / 2}" cy="${cy}" r="${r}" fill="${c.bg}" stroke="${c.border}" stroke-width="1.5" opacity="0.7"/>`;
      svg += `<text x="${w / 2}" y="${cy}" text-anchor="middle" dominant-baseline="central" font-family="'DM Sans',sans-serif" font-size="11" fill="${c.text}" font-weight="500">${_labelFromStep(items[0], 5)}</text>`;
    } else if (n === 2) {
      svg += `<circle cx="${w / 2 - 30}" cy="${cy}" r="${r}" fill="${c.bg}" stroke="${c.border}" stroke-width="1.5" opacity="0.6"/>`;
      svg += `<circle cx="${w / 2 + 30}" cy="${cy}" r="${r}" fill="${c.bg}" stroke="${c.border}" stroke-width="1.5" opacity="0.6"/>`;
      svg += `<text x="${w / 2 - 45}" y="${cy}" text-anchor="middle" dominant-baseline="central" font-family="'DM Sans',sans-serif" font-size="10" fill="${c.text}" font-weight="500">${_labelFromStep(items[0], 4)}</text>`;
      svg += `<text x="${w / 2 + 45}" y="${cy}" text-anchor="middle" dominant-baseline="central" font-family="'DM Sans',sans-serif" font-size="10" fill="${c.text}" font-weight="500">${_labelFromStep(items[1], 4)}</text>`;
    } else {
      const positions = [[w / 2, cy - 28], [w / 2 - 36, cy + 24], [w / 2 + 36, cy + 24]];
      const labelPos = [[w / 2, cy - 56], [w / 2 - 56, cy + 48], [w / 2 + 56, cy + 48]];
      positions.forEach(([px, py], i) => {
        svg += `<circle cx="${px}" cy="${py}" r="${r}" fill="${c.bg}" stroke="${c.border}" stroke-width="1.5" opacity="0.5"/>`;
      });
      labelPos.forEach(([px, py], i) => {
        svg += `<text x="${px}" y="${py}" text-anchor="middle" dominant-baseline="central" font-family="'DM Sans',sans-serif" font-size="10" fill="${c.text}" font-weight="500">${_labelFromStep(items[i], 4)}</text>`;
      });
    }
    svg += '</svg>';
    return svg;
  },

  // ─── TIMELINE: horizontal sequence with markers ───
  timeline(labels, c) {
    const n = Math.min(labels.length, 6);
    const items = labels.slice(0, n);
    const w = 440, h = 200;
    const lineY = h / 2;
    const startX = 40, endX = w - 40;
    const gap = (endX - startX) / (n - 1 || 1);
    let svg = `<svg viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg">`;
    // Main line
    svg += `<line x1="${startX}" y1="${lineY}" x2="${endX}" y2="${lineY}" stroke="${c.border}" stroke-width="2"/>`;
    items.forEach((l, i) => {
      const x = n === 1 ? w / 2 : startX + i * gap;
      // dot
      svg += `<circle cx="${x}" cy="${lineY}" r="6" fill="${c.bg}" stroke="${c.border}" stroke-width="2"/>`;
      svg += `<circle cx="${x}" cy="${lineY}" r="3" fill="${c.text}"/>`;
      // label alternating above/below
      const above = i % 2 === 0;
      const ty = above ? lineY - 22 : lineY + 28;
      svg += `<text x="${x}" y="${ty}" text-anchor="middle" dominant-baseline="${above ? 'auto' : 'hanging'}" font-family="'DM Sans',sans-serif" font-size="10" fill="${c.text}" font-weight="500">${_labelFromStep(l, 6)}</text>`;
    });
    svg += '</svg>';
    return svg;
  },
};
