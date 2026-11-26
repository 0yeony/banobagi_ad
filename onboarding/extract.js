// 렌더된 슬라이드(1920x1080 section)에서 도형·글자·이미지 위치를 뽑아 base64 JSON으로 남긴다.
(function () {
  function rgba(c) {
    const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(",").map(s => parseFloat(s));
    if (p.length === 4 && p[3] === 0) return null;
    return { hex: p.slice(0, 3).map(v => Math.round(v).toString(16).padStart(2, "0")).join("").toUpperCase(), a: p.length === 4 ? p[3] : 1 };
  }
  const TEXT = new Set(["P", "H1", "H2", "H3", "TD", "TH"]);
  function runsOf(el, rect) {
    // 글자 단위로 줄바꿈 위치를 찾아 브라우저와 같은 줄로 나눈다
    const runs = []; let lastTop = null;
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT);
    let n;
    while ((n = walker.nextNode())) {
      if (n.nodeType === 1) { if (n.tagName === "BR") { runs.push({ br: true }); lastTop = null; } continue; }
      const pe = n.parentElement, cs = getComputedStyle(pe);
      const bold = /Bold/.test(cs.fontFamily) || parseInt(cs.fontWeight) >= 600;
      const col = rgba(cs.color), size = parseFloat(cs.fontSize);
      const a = pe.closest("a");
      const t = n.textContent; let buf = "";
      const r = document.createRange();
      for (let i = 0; i < t.length; i++) {
        r.setStart(n, i); r.setEnd(n, i + 1);
        const rs = r.getClientRects(); if (!rs.length) { continue; }
        const top = rs[0].top;
        if (lastTop !== null && top > lastTop + size * 0.6) {
          if (buf) runs.push({ t: buf, b: bold, c: col && col.hex, s: size, h: a ? a.href : null });
          buf = ""; runs.push({ br: true });
          if (t[i] === " ") { lastTop = top; continue; }
        }
        lastTop = top; buf += t[i];
      }
      if (buf) runs.push({ t: buf, b: bold, c: col && col.hex, s: size, h: a ? a.href : null });
    }
    // 앞뒤 공백 줄 정리
    while (runs.length && runs[0].br) runs.shift();
    while (runs.length && runs[runs.length - 1].br) runs.pop();
    return runs;
  }
  const out = [];
  document.querySelectorAll("section").forEach(sec => {
    const sb = sec.getBoundingClientRect();
    const items = [];
    const bg = rgba(getComputedStyle(sec).backgroundColor);
    const aside = sec.querySelector("aside");
    const R = (r) => ({ x: r.left - sb.left, y: r.top - sb.top, w: r.width, h: r.height });
    sec.querySelectorAll("*").forEach(el => {
      const cs = getComputedStyle(el);
      if (cs.display === "none" || el.closest("aside")) return;
      const r = el.getBoundingClientRect(); if (r.width === 0 || r.height === 0) return;
      const box = R(r);
      const fill = rgba(cs.backgroundColor);
      const bw = ["Top", "Right", "Bottom", "Left"].map(s => parseFloat(cs["border" + s + "Width"]) || 0);
      const bc = ["Top", "Right", "Bottom", "Left"].map(s => rgba(cs["border" + s + "Color"]));
      const rad = parseFloat(cs.borderTopLeftRadius) || 0;
      const allBorder = bw.every(v => v > 0 && v === bw[0]) && bc[0];
      if (el.tagName === "IMG") {
        // object-fit: contain 계산
        const nw = el.naturalWidth, nh = el.naturalHeight; let ix = box.x, iy = box.y, iw = box.w, ih = box.h;
        const bl = bw[3], bt = bw[0];
        const cw = box.w - bw[1] - bw[3], ch = box.h - bw[0] - bw[2];
        if (nw && nh) { const k = Math.min(cw / nw, ch / nh); iw = nw * k; ih = nh * k; ix = box.x + bl + (cw - iw) / 2; iy = box.y + bt + (ch - ih) / 2; }
        if (fill || allBorder) items.push({ k: "rect", ...box, fill: fill && fill.hex, line: allBorder ? bc[0].hex : null, lw: bw[0], rad });
        items.push({ k: "img", src: decodeURIComponent(el.src.replace("file:///", "")), alt: el.alt, x: ix, y: iy, w: iw, h: ih });
        return;
      }
      if (fill || allBorder) {
        const ell = rad >= Math.min(box.w, box.h) / 2 - 0.5 && Math.abs(box.w - box.h) < 1;
        items.push({ k: ell ? "ell" : "rect", ...box, fill: fill && fill.hex, line: allBorder ? bc[0].hex : null, lw: allBorder ? bw[0] : 0, rad });
      }
      if (!allBorder) {
        // 한쪽 테두리만 있는 경우 (표 줄, 질문 구분선)
        [[0, box.x, box.y, box.w, 0], [2, box.x, box.y + box.h, box.w, 0]].forEach(([i, x, y, w]) => {
          if (bw[i] > 0 && bc[i]) items.push({ k: "line", x, y: y - (i === 2 ? bw[i] / 2 : -bw[i] / 2), w, color: bc[i].hex, lw: bw[i] });
        });
      }
      if (TEXT.has(el.tagName)) {
        const pl = parseFloat(cs.paddingLeft), pt = parseFloat(cs.paddingTop), pr = parseFloat(cs.paddingRight), pb = parseFloat(cs.paddingBottom);
        const runs = runsOf(el, r);
        if (runs.some(x => x.t && x.t.trim())) {
          items.push({ k: "text", x: box.x + bw[3] + pl, y: box.y + bw[0] + pt, w: box.w - pl - pr - bw[1] - bw[3], h: box.h - pt - pb - bw[0] - bw[2],
            lh: parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.2, align: cs.textAlign, runs });
        }
      }
    });
    out.push({ id: sec.id, bg: bg && bg.hex, notes: aside ? aside.textContent.trim() : "", items });
  });
  const p = document.createElement("pre"); p.id = "DATA";
  p.textContent = btoa(unescape(encodeURIComponent(JSON.stringify(out))));
  document.body.appendChild(p);
})();
