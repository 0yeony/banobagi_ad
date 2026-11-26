// extract.js가 뽑은 슬라이드 배치(JSON)로 편집 가능한 PPTX를 만든다.
// 사용: node build_pptx.js <layout.json> <out.pptx>
const fs = require("fs");
const PptxGenJS = require("pptxgenjs");
const [, , IN, OUT] = process.argv;
const deck = JSON.parse(fs.readFileSync(IN, "utf8"));
const F = "Pretendard";
const X = (px) => px / 144;   // 1920px = 13.333in
const PT = (px) => px / 2;    // 1px = 0.5pt

const pptx = new PptxGenJS();
pptx.layout = "LAYOUT_WIDE";
pptx.title = "바노바기 메타 광고 세팅 온보딩";

for (const sd of deck) {
  const s = pptx.addSlide();
  s.background = { color: sd.bg || "F6F5F1" };
  if (sd.notes) s.addNotes(sd.notes);
  for (const it of sd.items) {
    if (it.k === "rect" || it.k === "ell") {
      const o = { x: X(it.x), y: X(it.y), w: X(it.w), h: X(it.h),
        fill: it.fill ? { color: it.fill } : { type: "none" },
        line: it.line ? { color: it.line, width: Math.max(0.5, it.lw * 0.75) } : { type: "none" } };
      if (it.k === "ell") s.addShape(pptx.ShapeType.ellipse, o);
      else if (it.rad > 0) s.addShape(pptx.ShapeType.roundRect, { ...o, rectRadius: Math.min(0.5, it.rad / Math.min(it.w, it.h)) });
      else s.addShape(pptx.ShapeType.rect, o);
    } else if (it.k === "line") {
      s.addShape(pptx.ShapeType.line, { x: X(it.x), y: X(it.y), w: X(it.w), h: 0, line: { color: it.color, width: Math.max(0.5, it.lw * 0.75) } });
    } else if (it.k === "img") {
      s.addImage({ path: it.src, x: X(it.x), y: X(it.y), w: X(it.w), h: X(it.h), altText: it.alt || "" });
    } else if (it.k === "text") {
      const runs = [];
      it.runs.forEach((r, i) => {
        if (r.br) { if (runs.length) runs[runs.length - 1].options.breakLine = true; else runs.push({ text: "", options: { breakLine: true } }); return; }
        const o = { fontSize: PT(r.s), bold: !!r.b, color: r.c || "1B2433" };
        if (r.h && /^https?:/.test(r.h)) o.hyperlink = { url: r.h };
        runs.push({ text: r.t, options: o });
      });
      const align = it.align === "center" ? "center" : (it.align === "right" || it.align === "end") ? "right" : "left";
      s.addText(runs, { x: X(it.x), y: X(it.y), w: X(it.w + (align === "left" ? 24 : 0)), h: X(Math.max(it.h, it.lh)),
        fontFace: F, margin: 0, valign: "top", align, lineSpacing: PT(it.lh), wrap: false, fit: "none" });
    }
  }
}
pptx.writeFile({ fileName: OUT }).then(f => console.log("saved", f, deck.length, "slides"));
