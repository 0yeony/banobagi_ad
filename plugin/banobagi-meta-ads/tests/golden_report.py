"""견본 일일 리포트 생성기 — references/examples/daily-report-example.md 의 모든 숫자를 계산한다.
데이터: 2026-11-23 실계정 읽기 조회(세트 레벨 6개 기간 + 광고 레벨 최근 7일 + 광고 레벨 누적).
실행: python3 tests/golden_report.py  (플러그인 폴더에서)"""
from datetime import datetime, timedelta, timezone
KST=timezone(timedelta(hours=9))
W={  # (spend, purchases, value, cost_per_link_click, link_ctr%, cpm, freq)
 'yday':{'warm':(129702,1,4970,4472,0.340056,15209,2.239),'cold':(101184,0,0,946,1.134677,10730,1.506)},
 'dby': {'warm':(154402,2,27800,3431,0.519271,17817,2.154),'cold':(85931,0,0,859,1.235178,10614,1.590)},
 '7d':  {'warm':(1208686,33,408130,2529,0.670068,16944,4.074),'cold':(435897,1,4970,856,1.212222,10381,2.172)},
 'p7d': {'warm':(945559,44,604900,2909,0.672113,19555,3.181),'cold':(641959,1,6900,814,1.5694,12769,1.851)},
 # 월 비교는 그 기간에 광고비가 있는 모든 전환 세트(2026-11-23 재조회). 구매 지표가 purchase인 세트는 PURCHASE_IND로 따로 둔다.
 'mon': {'warm':(2837283,121,1841630,2852,0.688391,19630,4.961),'cold2':(1077856,2,11870,830,1.406848,11682,2.147),'re_yeon':(237304,2,29800,650,1.334016,8673,0)},
 'lmon':{'warm':(3049777,109,2155670,1974,1.116168,22033,3.207),'meme':(604689,4,32800,423,1.821194,7706,0),'ppl2':(1424086,7,336040,330,2.818502,9300,0),
         'model':(420676,5,52300,2324,0.867897,20171,0),'new30':(668797,11,152100,1769,1.093908,19355,0),'re_yeon':(776293,23,798990,563,1.337656,7536,0)},
}
PURCHASE_IND={  # indicator catalog_segment_actions:purchase — omni_purchase와 합치지 않음
 'mon': {'cold_new_purchase_Maximize-value':(377034,0,0,917,0.771773,7080)},
 'lmon':{'cold_new_purchase_Maximize-value':(787749,2,29800,554,1.253833,6941),'cold_broad_purchase_maximize-value_ppl':(48248,0,0,1122,1.381748,15504)},
}
def comb(w,extra=None):
    allv=list(w.values())+list((extra or {}).values())
    sp_all=sum(v[0] for v in allv)                      # 광고비: 전체 세트
    sp=sum(v[0] for v in w.values()); pur=sum(v[1] for v in w.values()); val=sum(v[2] for v in w.values())  # 구매·전환값·ROAS·CPR: omni_purchase 세트
    imp=sum(v[0]/v[5]*1000 for v in allv if v[5]); clk=sum(v[0]/v[3] for v in allv if v[3])
    return dict(sp=sp_all,sp_omni=sp,pur=pur,val=val,roas=val/sp*100,cpr=sp/pur if pur else None,cpm=sp_all/imp*1000,cpcl=sp_all/clk,ctr=clk/imp*100)
C={k:comb(v,PURCHASE_IND.get(k)) for k,v in W.items()}
assert C['mon']['sp']==4529477
f=lambda n:'—' if n is None else f"{round(n):,}"
pct=lambda n:f"{n:.1f}%"
chg=lambda a,b:'—' if not b else f"{(a-b)/b*100:+.1f}%"
pp=lambda a,b:f"{a-b:+.1f}%p"
ASOF=datetime(2026,11,20,8,0,tzinfo=KST)
ads=[ # set, name, created(KST), spend7, pur7, val7, link_ctr7, cpm7, life_spend, life_pur
('warm','catalogue(카탈로그)','2026-09-11 16:16',541685,25,290930,0.388,15573,2348660,137),
('warm','남보라-banner-푸딩같이','2026-10-21 17:02',225396,1,14900,0.960,24588,1073355,44),
('warm','USP-02-쫀득에센스','2026-11-13 11:39',179237,4,59600,0.965,14779,179237,4),
('warm','USP-01-수분광채','2026-11-13 11:39',90357,2,27800,0.839,18053,90357,2),
('warm','USP-02-2-화잘먹','2026-11-13 11:40',65665,1,14900,0.682,15443,65665,1),
('warm','안소희-02-수분광채','2026-11-13 15:43',38988,0,0,1.205,16776,38988,0),
('warm','안소희-01-비타민케어','2026-11-13 15:43',35136,0,0,0.949,18532,35136,0),
('warm','안소희-03-3층레이어','2026-11-13 15:43',32222,0,0,1.180,18102,32222,0),
('cold','USP-02-쫀득에센스_cold','2026-11-13 11:12',96168,1,4970,1.084,8479,96168,1),
('cold','안소희-03-3층레이어_cold','2026-11-13 15:43',93272,0,0,1.110,9415,93272,0),
('cold','안소희-01-비타민케어_cold','2026-11-13 15:43',62461,0,0,1.168,10727,62461,0),
('cold','남보라-native-여배우남보라_cold','2026-11-05 15:06',59273,0,0,2.376,20120,328728,0),
('cold','USP-01-수분광채_cold','2026-11-13 11:12',50437,0,0,1.004,9380,50437,0),
('cold','남보라-banner-최강동안_cold','2026-11-05 15:06',35679,0,0,1.724,13670,222784,0),
('cold','안소희-02-수분광채_cold','2026-11-13 15:43',24292,0,0,1.067,10796,24292,0),
('cold','USP-02-2-화잘먹_cold','2026-11-13 11:13',11489,0,0,0.619,8886,11489,0),
]
END_1120={'남보라-banner-푸딩같이','남보라-native-여배우남보라_cold','남보라-banner-최강동안_cold'}
def age(ts): return int((ASOF-datetime.strptime(ts,'%Y-%m-%d %H:%M').replace(tzinfo=KST)).total_seconds()//86400)
def sig(a):
    st,name,cr,sp,n,val,ctr,cpm,ls,ln=a; ag=age(cr); new=ag<7
    roas=val/sp*100; cpr=sp/n if n else None; good=cpr is not None and cpr<=35521
    end=' · 사용 종료일 11/20 → 11/21 끄기 제안' if name in END_1120 else ''
    if n==0:
        if ln>0: return '🟡 관찰',f'최근 7일 구매 0 · 누적 구매 {ln}건'+end
        if ls>=70000: return ('🔴 후보(D+7 전)' if new else '🔴 중단 후보'),(f'누적 {f(ls)}원·구매 0'+(' — D+7 이후 재판정(기여 지연)' if new else ' — 끄기 제안')+end)
        return '🟡 관찰',f'누적 구매 0 — {f(70000-ls)}원 더 쓰면 중단 후보'+end
    note=f'CPR {f(cpr)}원'+(' (목표 이하)' if good else '')
    if ctr<0.5 and not good: return '🔴 중단 후보',f'링크 CTR {ctr:.2f}%'+end
    if new: return '🟡 관찰(신규)',f'생성 {ag}일 — D+7부터 ROAS 판단'+end
    if good and roas<180: return '🟡 유지·관찰',f'{note} — 구매가 나오는 소재라 줄이지 않음'+end
    if roas<40:
        drop=f' (누적 {ln}건·CPR {f(ls/ln)}원 → 최근 급락, 소재 피로)' if ln and ls>sp*1.2 else ''
        return '🔴 중단 후보',f'최근 7일 ROAS {roas:.1f}%{drop}'+end
    if roas<100: return '🟠 감액·교체 후보',note+end
    return '🟡 관찰',note+end
def rows(setname):
    out=[]
    for a in ads:
        if a[0]!=setname: continue
        st,name,cr,sp,n,val,ctr,cpm,ls,ln=a; s,d=sig(a)
        out.append(f"| {name} | {cr[5:10].replace('-','/')} | {age(cr)} | {f(sp)} | {n} | {f(sp/n) if n else '—'} | {val/sp*100:.1f}% | {ctr:.2f}% | {f(cpm)} | {f(ls)} / {ln} | {s} | {d} |")
    return '\n'.join(out)
assert sum(a[3] for a in ads if a[0]=='warm')==1208686 and sum(a[4] for a in ads if a[0]=='warm')==33
assert sum(a[3] for a in ads if a[0]=='cold')+2826==435897
def build():
    y=W['yday']; tot=C['yday']; sw=y['warm'][0]/tot['sp']*100
    head="| 소재 | 생성일 | D+ | 광고비 | 구매 | CPR | ROAS | 링크 CTR | CPM | 누적 광고비 / 구매 | 신호 | OFF 필요 시점 · 메모 |\n|---|---|---|---|---|---|---|---|---|---|---|---|\n"
    def line(lbl,key,fmt,delta):
        a=[C[k][key] for k in ('yday','dby','7d','p7d','mon','lmon')]
        return f"| {lbl} | {fmt(a[0])} | {fmt(a[1])} | {delta(a[0],a[1])} | {fmt(a[2])} | {fmt(a[3])} | {delta(a[2],a[3])} | {fmt(a[4])} | {fmt(a[5])} | " + ('부분 데이터' if key in ('sp','sp_omni','pur','val') else delta(a[4],a[5])) + " |"
    cnt=lambda n:str(n)
    ctrf=lambda n:f"{n:.2f}%"
    tbl2="\n".join([
      line('광고비(전체 세트)','sp',f,chg), line('광고비(구매 집계 세트)','sp_omni',f,chg), line('구매','pur',cnt,chg), line('전환값','val',f,chg),
      line('ROAS','roas',pct,pp), line('CPR','cpr',f,chg), line('링크 클릭당 비용','cpcl',f,chg),
      line('링크 CTR','ctr',ctrf,pp), line('CPM','cpm',f,chg)])
    return f"""# 견본: 일일 리포트 (실계정 드라이런 · 기준일 2026-11-19)

> v0.3.1 검증 때 meta-daily-report 절차를 실계정(읽기 전용)으로 돌려 만든 정답 예시다. 모든 숫자는 `tests/golden_report.py`로 계산했다.
> - 기준일 2026-11-19(어제), 리포트 시점 11/20 08:00으로 놓고 실제 조회는 2026-11-23에 했다.
> - **상태·예산은 적지 않았다**: 11/23 조회 값은 11/20 당시와 다를 수 있다(캠페인은 11/20경 정지, cold 예산도 이후 바뀐 것으로 보임).
> - 공유 항목 구매는 7일 기여라 11/26 전까지는 같은 날짜를 다시 조회하면 구매·전환값이 조금 늘 수 있다(인수 테스트 B-2 허용 오차).

---

# 바노바기 메타 광고 일일 리포트 — 2026-11-19(목) 기준 (실제 조회 2026-11-23)

한 줄 결론: 전환 ROAS 어제 {pct(C['yday']['roas'])}, 최근 7일 {pct(C['7d']['roas'])}로 **중단선(40%) 아래**입니다. warm은 구매가 나오지만 7일 CPR이 목표를 넘었고({f(1208686/33)}원), cold는 7일 동안 구매 1건입니다. 오늘 할 일: cold의 누적 구매 0 소재 정리와 cold 예산 점검(진단 먼저).

⚠ 확인 필요
- 사용 종료일이 오늘(11/20)인 소재 3개: 남보라-banner-푸딩같이(warm), 여배우남보라_cold, 최강동안_cold → 내일(11/21) 끄기 제안(선례: 종료 다음 날 끔).
- cold 세트 소재 과다: 최근 7일 광고비가 나간 소재 8개(기준 3~5개) → 예산이 흩어짐.
- 행사 일정 미등록: 시트에 '행사 캘린더' 탭이 없어 빅세일 4~6주 전인지 판단하지 못했습니다.
- 장부 대조: 기준일 시점 재현이라 생략(평소에는 최근 7일 활동 로그와 '세팅 요청' 탭을 대조).

① 어제(11/19) 핵심 지표

| 캠페인 · 세트 | 역할 | 광고비 | 구매 | CPR | 전환값 | ROAS | 링크 클릭당 | 링크 CTR | CPM | 빈도 |
|---|---|---|---|---|---|---|---|---|---|---|
| conv_all_catalogue-off · warm_view30_purchase | 전환(리타겟팅) | {f(y['warm'][0])} | 1 | {f(y['warm'][0])} | 4,970 | {pct(4970/129702*100)} | 4,472 | 0.34% | 15,209 | 2.2 |
| conv_all_model-F · cold_new_purchase | 전환(신규) | {f(y['cold'][0])} | 0 | — | 0 | 0.0% | 946 | 1.13% | 10,730 | 1.5 |
| **전환 합계** | | **{f(tot['sp'])}** | **{tot['pur']}** | **{f(tot['cpr'])}** | **{f(tot['val'])}** | **{pct(tot['roas'])}** | {f(tot['cpcl'])} | {tot['ctr']:.2f}% | {f(tot['cpm'])} | |

지출 비중: warm {sw:.0f}% · cold {100-sw:.0f}%. 캠페인 레벨 구매는 측정이 섞여(mixed) 와서 세트 값을 더했습니다.

② 기간 비교 (전환 합계)

| 지표 | 어제 | 그제 | 증감 | 최근 7일 | 직전 7일 | 증감 | 이번 달(1~19일, 전 세트) | 지난 달(10월, 전 세트) | 증감 |
|---|---|---|---|---|---|---|---|---|---|
{tbl2}

이번 달·지난 달 열은 그 기간에 광고비가 있는 **모든 전환 세트**입니다(11월 4개, 10월 8개 — 10월에는 cold_broad 세트들과 RE_0710~0809_Yeon도 운영). 광고비(전체 세트)와 링크 지표는 전체 세트, 구매·전환값·ROAS·CPR은 '광고비(구매 집계 세트)' 행의 세트(구매 지표가 `omni_purchase`) 기준입니다 — ROAS·CPR은 그 행으로 나눠 검산하세요. 지표가 `purchase`인 세트는 합치지 않고 따로 봅니다: 11월 cold_new_purchase_Maximize-value 377,034원·0건, 10월 같은 세트 787,749원·2건(29,800원)과 cold_broad_ppl 48,248원·0건. 합계의 링크 CTR·CPM·링크 클릭당 비용은 세트 값으로 노출·클릭을 역산해 합친 값입니다.

세트별 최근 7일 vs 직전 7일:
- warm: ROAS {604900/945559*100:.1f}% → {408130/1208686*100:.1f}%, CPR {f(945559/44)} → {f(1208686/33)}원(목표 초과로 바뀜), 빈도 3.2 → 4.1(피로 신호).
- cold: ROAS {6900/641959*100:.2f}% → {4970/435897*100:.2f}%, 7일마다 구매 1건. 11/5 시작 후 거의 구매를 만들지 못했습니다.

③ 소재 신호등 (최근 7일 11/13~19 · 같은 세트 안에서만 비교 · 70,000원·구매 0 규칙은 생성 이후 누적)

범례: 🟢 증액·유지 / 🟡 관찰 / 🟠 감액·교체 / 🔴 중단 후보 · D+는 11/20 08:00 기준 생성 후 일수

warm

{head}{rows('warm')}

cold

{head}{rows('cold')}
| 이주연 4개(11/12 종료) | 11/05 | 14 | 2,826 | 0 | — | — | — | — | — | — | 11/13에 꺼짐(장부 R-1113) |

- 프로모션(오특) 트랙: 해당 없음.
- 위너 판정: 확정 없음. catalogue는 생성 7일 이상·누적 구매 137건으로 시간·표본 게이트 충족, 학습 상태는 광고 관리자 '게재' 열 확인 필요. CPR·ROAS 모두 기준선(밀착감-03, CPR 35,521·ROAS 약 41%)보다 좋음.

④ 테스트 캠페인 이관 후보
해당 없음 — 운영 중인 테스트 캠페인이 없습니다.

⑤ 오늘의 운영 제언

(a) 끄기 후보
- 지금: cold 누적 구매 0·누적 70,000원 초과 2개 — 여배우남보라_cold(누적 328,728원), 최강동안_cold(누적 222,784원). 둘 다 사용 종료일도 11/20.
- 내일(11/21): 사용 기간이 끝난 남보라-banner-푸딩같이(warm). 누적으로는 좋았던 소재(44건·CPR 24,394원)지만 최근 7일 ROAS 6.6%로 급락.
- 끈 뒤 세트 활성 소재가 5개 미만이 되는지 실행 직전 재조회로 확인하고, 그러면 신규 1~2개 보충을 같이 제안합니다.
→ 하려면: "cold 남보라 2개 꺼줘"

(b) 증액 후보 — 없음. catalogue는 CPR이 좋지만 warm 빈도가 4.1이라 지금 예산을 늘리면 CPM이 오를 수 있습니다.

(c) 신규·교체 슬롯 — 11/13 신규 소재(D+6)는 내일(D+7)부터 ROAS로 판단합니다. cold 안소희-03_cold(누적 93,272원·구매 0)는 D+7에 다시 보고 구매 0이면 끄기 제안. cold는 소재가 8개로 많아 3~5개로 줄이는 방향이 맞습니다.
→ 하려면: "내일 아침 퀵 보고 예약해줘"

(d) 예산 재배분 — cold_new_purchase_Maximize-value2-1105 세트는 이번 달 1,077,856원에 구매 2건(CPR 약 538,928원). cold 예산 −20% 또는 일시 중지를 검토할 만합니다. 금액은 실행 직전 현재 예산을 다시 읽어 계산합니다. cold는 11/5 생성이라 학습 상태를 광고 관리자에서 먼저 확인하세요. warm 증액은 빈도 때문에 권하지 않습니다.
→ 하려면: "cold 왜 구매가 안 나와?"(진단 먼저)

(e) 테스트 → 본 캠페인 이관 — 해당 없음.

주의: 11/20 당일분은 포함하지 않았습니다. 최근 7일 구매는 기여 지연으로 다음 주까지 늘 수 있습니다. warm 광고 단위 광고비 합계 1,208,686원 = 세트 값, cold 광고 단위 합계 435,897원(꺼진 이주연 4개 2,826원 포함) = 세트 값.

다음에 할 수 있는 말: "cold 남보라 2개 꺼줘" · "cold 왜 구매가 안 나와?" · "대시보드 열어줘"
"""
if __name__=='__main__':
    open('references/examples/daily-report-example.md','w',encoding='utf-8').write(build())
    print('written; 7d ROAS %.1f%% CPR %s'%(C['7d']['roas'],f(C['7d']['cpr'])))
