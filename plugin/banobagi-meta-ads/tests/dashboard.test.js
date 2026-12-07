// 실행: node tests/dashboard.test.js  (플러그인 폴더에서). 2026-11 실측 응답(신형식)과 2026-06 응답(구형식)으로 파서·신호등을 검증한다.
// ---- part 1: 형식·신호등 ----
(()=>{
const fs=require('fs');
const h=JSON.parse(fs.readFileSync('hooks/hooks.json','utf8'));
const wm=new RegExp(h.hooks.PreToolUse[0].matcher);
const pre='mcp__3d057f40-1761-4b27-b005-2d11c56d4113__ads_';
const cases={update_entity:true,catalog_event_source_disconnect:true,finalize_upload:true,get_ad_entities:false,insights_performance_trend:false,catalog_list_products:false,catalog_event_source_get_health:false,account_get_activity_logs:false};
let ok=true; for(const [k,v] of Object.entries(cases)){ if(wm.test(pre+k)!==v){ok=false;console.log('JS MISMATCH',k);} }
console.log('JS regex check:',ok?'PASS':'FAIL');

// ---- dashboard parser test ----
const html=fs.readFileSync('assets/dashboard-template.html','utf8');
const js=html.split('<script>')[1].split('</script>')[0];
const slice=js.slice(js.indexOf('const TH ='), js.indexOf('const CAMP_F'));
const vm=require('vm'); const ctx={window:{cowork:{}}}; vm.createContext(ctx); vm.runInContext(slice+';this.T={toNum,money,pctv,result,parseEntities,signal,fmtW,fmtP};',ctx); const T=ctx.T;
const {money,pctv,result,parseEntities,signal}=T;
const eq=(a,b,m)=>{ const p=JSON.stringify(a)===JSON.stringify(b); console.log((p?'PASS ':'FAIL ')+m+(p?'':'  got '+JSON.stringify(a)+' want '+JSON.stringify(b))); return p; };
// 신형식(2026-11 실측)
eq(money({value:"1828315",unit:"KRW"}),1828315,'new money object');
eq(result({indicator:"catalog_segment_actions:omni_purchase",values:[{attribution_windows:["default"],value:"55"}]}),{n:55,ind:"catalog_segment_actions:omni_purchase",ok:true},'new results values');
eq(result({indicator:"catalog_segment_actions:omni_purchase",value:"Not available"}),{n:0,ind:"catalog_segment_actions:omni_purchase",ok:true},'new Not available with indicator = 0 measured');
eq(result({indicator:"mixed",value:"Not available"}),{n:0,ind:"mixed",ok:false},'campaign mixed = not measurable');
eq(pctv("1.311015"),1.311015,'website_ctr plain number');
eq(money(null),0,'null cost_per_link_click');
eq(money({value:"Not available (mixed)"}),0,'cost_per_result mixed');
// 구형식(2026-06 실측)
eq(money("₩289,234 KRW"),289234,'old money string');
eq(result({value:"3 (Purchases with shared items)"}),{n:3,ind:null,ok:true},'old results object string');
eq(result([{indicator:"catalog_segment_value:omni_purchase",values:[{value:"₩57,800 KRW",attribution_windows:["default"]}]}]).n,57800,'old result_values array');
eq(result("Not available").ok,false,'old Not available string');
eq(pctv("1.52%"),1.52,'old ctr percent');
eq(money({value:"₩96,411 KRW (Purchases with shared items)"}),96411,'old cost_per_result');
// parseEntities: ad_entities JSON string + pagination
const pe=parseEntities({ad_entities:JSON.stringify([{id:"1"}]),pagination:{next_cursor:"abc"}});
eq([pe.arr.length,pe.cur],[1,"abc"],'parseEntities string + cursor');
// 신호등 (실측 광고로)
const ad=(o)=>Object.assign({name:'261113_스태틱_바노바기_CPA_X',ageDays:10,spend:0,res:{n:0,ind:'x',ok:true},val:0,ctr:1},o);

eq(signal(ad({spend:165046,res:{n:0,ok:true},val:0,ctr:2.15})).k,'stop','cold ad: 165k spend 0 purchase → stop');
eq(signal(ad({spend:165046,res:{n:0,ok:true},ageDays:3,ctr:2.15})).t,'🔴 후보(D+7 전)','new ad <7d with 0 purchase → flagged with attribution caution');
eq(signal(ad({spend:30000,res:{n:0,ok:true},ctr:1.2})).k,'watch','30k spend 0 purchase → watch');
eq(signal(ad({spend:183206,res:{n:4,ok:true},val:59600,ctr:0.96})).k,'stop','ROAS 32.5% → stop candidate');
eq(signal(ad({spend:100000,res:{n:5,ok:true},val:150000,ctr:1})).k,'watch','ROAS 150% → watch');
eq(signal(ad({spend:100000,res:{n:5,ok:true},val:250000,ctr:1})).k,'up','ROAS 250% → up candidate');
eq(signal(ad({name:'261101_스태틱_바노바기_CPA_오특-01',spend:100000,res:{n:9,ok:true},val:300000})).k,'promo','오특 → promo track');
eq(signal(ad({spend:100000,res:{n:0,ind:'mixed',ok:false}})).k,'na','unmeasurable → na');
eq(signal(ad({spend:883706,res:{n:39,ok:true},val:436960,ctr:0.40})).k,'watch','catalogue 14d: CPR 22.6k ≤ target → protected');
eq(/목표 이하/.test(signal(ad({spend:883706,res:{n:39,ok:true},val:436960,ctr:0.40})).d),true,'catalogue note mentions CPR under target');
eq(signal(ad({spend:200000,res:{n:2,ok:true},val:30000,ctr:0.4})).k,'stop','CPR 100k > target & CTR 0.4% → still stop');
eq(signal(ad({spend:541685,res:{n:25,ok:true},val:290930,ctr:0.388})).k,'watch','catalogue live data: CPR 21.7k ≤ target → 🟡 유지·관찰 (not cut)');
eq(signal(ad({spend:225396,res:{n:1,ok:true},val:14900,ctr:0.96,ageDays:29})).k,'stop','남보라 warm ROAS 6.6% CPR 225k → stop');

})();
// ---- part 2: 경계 사례 ----
(()=>{
const fs=require('fs'),vm=require('vm');
const html=fs.readFileSync('assets/dashboard-template.html','utf8');
const js=html.split('<script>')[1].split('</script>')[0];
const slice=js.slice(js.indexOf('const TH ='), js.indexOf('const CAMP_F'));
const ctx={window:{cowork:{}},console}; vm.createContext(ctx); vm.runInContext(slice+';this.T={toNum,money,pctv,result,parseEntities,signal,setY:(v)=>{YDAY=v},cur:()=>CUR};',ctx); const T=ctx.T;
let pass=0,fail=0; const eq=(a,b,m)=>{const p=JSON.stringify(a)===JSON.stringify(b); p?pass++:fail++; if(!p) console.log('FAIL',m,'got',JSON.stringify(a),'want',JSON.stringify(b));};
const ad=(o)=>Object.assign({name:'261113_스태틱_바노바기_CPA_X',ageDays:10,spend:0,res:{n:0,ok:true},val:0,vok:true,ctr:1},o);
// earlier set
eq(T.money({value:"1828315",unit:"KRW"}),1828315,'money obj');
eq(T.result({indicator:"mixed",value:"Not available"}).ok,false,'mixed');
eq(T.result({indicator:"x",value:"Not available"}),{n:0,ind:"x",ok:true},'NA with ind =0');
eq(T.money("₩289,234 KRW"),289234,'old money');
eq(T.signal(ad({spend:541685,res:{n:25,ok:true},val:290930,ctr:0.388})).k,'watch','catalogue protected');
eq(T.signal(ad({spend:225396,res:{n:1,ok:true},val:14900,ctr:0.96,ageDays:29})).k,'stop','남보라 warm 7d');
// lifetime zero-cut (new)
eq(T.signal(ad({spend:59273,res:{n:0,ok:true},ageDays:14,life:{spend:328728,n:0}})).k,'stop','여배우남보라_cold: 7d 59k but lifetime 328k 0 purchase → stop');
eq(T.signal(ad({spend:0+59273,res:{n:0,ok:true},ageDays:30,life:{spend:500000,n:12}})).k,'watch','7d 0 purchase but lifetime purchases → watch, not stop');
// edge cases
eq(T.signal(ad({spend:150000,res:{n:3,ok:true},val:0,vok:false})).k,'na','value unmeasured → na not stop');
eq(/생성일 확인 필요/.test(T.signal(ad({ageDays:null,spend:30000,res:{n:1,ok:true},val:10000})).d),true,'missing created_time → new + note');
T.setY(true); eq(T.signal(ad({spend:100000,res:{n:0,ok:true}})).t,'판정 보류','yesterday → hold'); T.setY(false);
eq(T.result(null).ok,false,'null'); eq(T.result([]).ok,false,'empty array');
eq(T.parseEntities({ad_entities:[{id:'1'}]}).arr.length,1,'non-string ad_entities');
T.money({value:"10",unit:"USD"}); eq(T.cur(),'USD ','currency unit picked');
console.log('PASS',pass,'FAIL',fail);

})();
