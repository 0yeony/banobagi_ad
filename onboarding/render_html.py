# 온보딩 덱(project/)을 한 장의 HTML로 펼친다. 이미지 blob 주소는 로컬 파일로 바꾼다.
# 사용: python render_html.py <onboarding 폴더> <출력.html> [extract.js]
import json, os, sys, re
W = sys.argv[1]  # onboarding 폴더
out = sys.argv[2]
P = os.path.join(W, "deck", "project")
img2 = os.path.abspath(os.path.join(W, "img")).replace("\\", "/")
img = img2
blobmap = {
 "78e7e542151c5228116159197830b059": img2 + "/n01_main.png",
 "101b7f5e749bb73abd0816bf2741914f": img2 + "/n02_status.png",
 "c541c618c2c01f70129a12b055d58040": img2 + "/n03_check.png",
 "6ccb65bd061b4945b62ba8af0d5cbf6d": img2 + "/n04_views.png",
 "a4a8efa15915e3cdc2fef208d1d82374": img2 + "/n05_guide.png",
 "8a448a04f5a1a5741ac77d8091261cb8": img2 + "/n06_newset.png",
 "976bddc90c71d86112b74cbd9997e504": img2 + "/n07_log.png",
 "60737af5a579b8db98fd8a1d07391b82": img2 + "/n09_tracking.png",
 "0ff187f40202e3e3780ca37962e54827": img + "/03_sets.png",
}
d = json.load(open(os.path.join(P, "deck.json"), encoding="utf-8"))
css = open(os.path.join(P, "deck.css"), encoding="utf-8").read()
fonts = "C:/Users/Administrator/AppData/Local/Microsoft/Windows/Fonts"
if not os.path.exists(fonts + "/Pretendard-Bold.ttf"):
    fonts = "C:/Windows/Fonts"
head = f"""<style>
@font-face {{ font-family:'Pretendard'; src:url('file:///{fonts}/Pretendard-Regular.ttf'); }}
@font-face {{ font-family:'Pretendard Bold'; src:url('file:///{fonts}/Pretendard-Bold.ttf'); }}
body {{ margin:0; }}
section {{ width:1920px; height:1080px; box-sizing:border-box; display:flex; flex-direction:column; overflow:hidden; position:relative; }}
aside {{ display:none; }}
{css}
</style>"""
secs = []
for sid in d["order"]:
    h = open(os.path.join(P, "slides", sid + ".html"), encoding="utf-8").read()
    h = re.sub(r"/_blob/([0-9a-f]{32})", lambda m: "file:///" + blobmap.get(m.group(1), "missing"), h)
    secs.append(h)
script = """<script>
document.fonts.ready.then(()=>{ setTimeout(()=>{
 const rep=[];
 document.querySelectorAll('section').forEach(s=>{
  const sb=s.getBoundingClientRect(); let maxb=0, maxr=0;
  s.querySelectorAll('*').forEach(e=>{const r=e.getBoundingClientRect(); if(r.height>0){maxb=Math.max(maxb,r.bottom-sb.top); maxr=Math.max(maxr,r.right-sb.left);}});
  rep.push(s.id+':'+Math.round(maxb)+'x'+Math.round(maxr));
 });
 const p=document.createElement('pre'); p.id='REPORT'; p.textContent=rep.join('\\n'); document.body.appendChild(p);
},300)});
</script>"""
if len(sys.argv) > 3:
    js = open(sys.argv[3], encoding="utf-8").read()
    script = "<script>document.fonts.ready.then(()=>{setTimeout(()=>{" + js + "},300)});</script>"
open(out, "w", encoding="utf-8").write("<!doctype html><html><head><meta charset='utf-8'>" + head + "</head><body>" + "\n".join(secs) + script + "</body></html>")
print(len(secs))
