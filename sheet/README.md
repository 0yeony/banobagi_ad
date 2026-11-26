# sheet

| 파일 | 내용 |
|---|---|
| `ai-work-guide.md` | 시트 `AI 작업 지침` 탭 사본 (원본은 시트) |
| `templates/ad-setup.csv` | `광고 세팅` 탭 머리글 (A–V) |
| `templates/new-adset.csv` | `새 세트` 탭 머리글 (A–Q) |
| `templates/work-log.csv` | `작업 기록` 탭 머리글 |
| `templates/ai-work-guide.csv` | `AI 작업 지침` 탭 머리글 |

`기준값`·`기본 세팅값` 탭은 계정 값과 운영 규칙이라 시트에서 직접 관리한다. 내용 요약은 [../docs/sheet.md](../docs/sheet.md)와 [../plugin/banobagi-meta-ads/config/accounts/banobagi.yaml](../plugin/banobagi-meta-ads/config/accounts/banobagi.yaml).

## 시트를 새로 만들 때 넣을 수식

`광고 세팅!Q1` (확인 자동, 한 칸에 넣으면 아래 행 전체 계산):
```
=ARRAYFORMULA({"확인(자동)";LET(m,IF(D2:D="","광고명 ","")&IF(E2:E="","세트 ","")&IF(F2:F="","형식 ","")&IF((F2:F<>"카탈로그")*(G2:G&H2:H=""),"파일 ","")&IF(I2:I="","기본텍스트 ","")&IF((A2:A<>"")*(COUNTIF(A2:A,A2:A)>1),"코드중복 ",""),IF(LEN(A2:A&D2:D&E2:E&G2:G&I2:I)=0,,IF((B2:B="등록됨")+(B2:B="켜짐")+(B2:B="꺼짐"),"등록 완료",IF(m="","OK","확인 필요: "&TRIM(m)))))})
```

`새 세트!M1`:
```
=ARRAYFORMULA({"확인(자동)";LET(m,IF(D2:D="","세트이름 ","")&IF(E2:E="","기반세트 ","")&IF(F2:F="","캠페인 ","")&IF((F2:F="새 캠페인")*(G2:G=""),"새캠페인이름 ","")&IF((D2:D<>"")*(COUNTIF(D2:D,D2:D)>1),"이름중복 ",""),IF(LEN(D2:D&E2:E&F2:F&G2:G)=0,,IF((B2:B="등록됨")+(B2:B="켜짐")+(B2:B="꺼짐"),"등록 완료",IF(m="","OK","확인 필요: "&TRIM(m)))))})
```

`기준값!Z2` (넣을 세트 드롭다운 목록):
```
={"cold, warm";"cold";"warm";IFERROR(FILTER('새 세트'!D2:D,'새 세트'!D2:D<>""),"")}
```

`기준값!B13` (다음 소재 코드):
```
="C-"&TEXT(MAX(ARRAYFORMULA(IFERROR(VALUE(REGEXEXTRACT('광고 세팅'!$A$2:$A,"^C-(\d+)$")),0)))+1,"000")
```

## 드롭다운
| 위치 | 값 |
|---|---|
| 광고 세팅 B, 새 세트 B (상태) | 작성 중, 등록 요청, 등록됨, 켜짐, 꺼짐, 보류, 오류 |
| 광고 세팅 E (넣을 세트) | `기준값!$Z$2:$Z$60` 범위 |
| 광고 세팅 F (형식) | 이미지, 영상, 카탈로그 |
| 광고 세팅 L (CTA) | SHOP_NOW, BUY_NOW, ORDER_NOW, LEARN_MORE, SIGN_UP |
| 광고 세팅 O, 새 세트 J·K | 날짜 |
| 새 세트 E (기반 세트) | cold, warm |
| 새 세트 F (캠페인) | 기반 세트와 같은 캠페인, 새 캠페인 |
