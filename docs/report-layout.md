# Original Sample QC Report 레이아웃 도식

**GARCREPORT_V2_261223** · [M010010 실제 보고서](../output/reports/M010010/original_sample_qc_rna.html) · [작성 규칙](original-sample-qc.md)

## 전체 배치

```text
관리번호                                                  GARCREPORT_V2_261223

[ GARC 로고 ]                                            [ 강원대학교병원 로고 ]

                          Original Sample QC Report
────────────────────────────────────────────────────────────────────────────────

 Summary
────────────────────────────────────────────────────────────────────────────────
         관리번호         │        연구책임자        │         주문일자
            값            │            값            │            값

   인계일    │   실험일    │   샘플 수   │    적합    │  확인필요  │   부적합
     값      │     값      │     값      │     값     │     값     │     값

 안내 및 유의사항  ·  00_info.md

 QC Result of RNA / DNA
────────────────────────────────────────────────────────────────────────────────
  Platform  │          모델명          │ Protocol name │       프로토콜명
    Kit     │    키트명     │ Cat. No. │ 카탈로그 번호 │ Supplier │   공급사

                    Sample Data Table  ·  아래 확대도 참조

 QC Method
────────────────────────────────────────────────────────────────────────────────
 장비명
   1. Measurement Principle
   2. Purity Assessment
   …  다음 장비가 있으면 번호를 이어서 표시

 유의사항
   ○  장비별 유의사항을 표시 순서대로 모아 작성
────────────────────────────────────────────────────────────────────────────────
 GARC · MULTI-OMICS CORE FACILITY
```

- **제목절**은 관리번호와 버전, 로고, 한 줄 제목, 구분선까지다. 관리번호는 Summary 입력값을 그대로 사용한다.
- **Summary**에는 3열 표와 6열 표 사이에 한 줄 간격을 둔다. 공통 안내는 한 번만 표시한다.
- **QC Result**에는 RNA 또는 DNA 중 하나를 표시한다. 사용한 장비만 NanoDrop → Qubit → TapeStation 순으로 배치한다. 각 장비에서 2행의 [Platform Metadata](platform.md) 아래에 파일별 시료 표를 둔다.
- **QC Method**는 해당 장비 문서를 파일명 앞 숫자 순으로 배치한다. 방법별 유의사항이 없으면 마지막 유의사항 절을 생략한다.

## NanoDrop Sample Data Table 확대도

[시료 입력표](../data/M010010/sample_manifest.csv)의 첫 두 행을 표시한 예시다. 도식의 열 너비는 설명용이다.

```text
 # │ Sample Name │      Purity       │Spectrometer │ Vol.  │  Total   │           Note
   │             │-------------------│             │       │  Amount  │
   │             │ 260/280 │ 260/230 │   [ng/µL]   │ [µL]  │   [ng]   │
───┼─────────────┼─────────┼─────────┼─────────────┼───────┼──────────┼──────────┼────────────────
 1 │     C1      │  1.967  │  1.121  │    362.6    │  20   │ 7,252.4  │ 확인필요 │ low A260/A230
 2 │     C2      │  1.998  │  1.715  │    434.2    │  20   │ 8,683.4  │   적합   │       —
```

| 영역 | 표 너비 | 표시 규칙 |
|---|---:|---|
| # · Sample Name | 4% · 14% | 번호와 시료명만 표시 |
| Purity | 9% + 9% | 머리글 둘째 줄부터 260/280, 260/230으로 분할 |
| Spectrometer · Vol. | 14% · 7% | 농도는 소수점 이하 1자리, 부피는 입력값 유지 |
| Total Amount | 13% | 원본 농도 × 부피, 천 단위 쉼표와 소수점 이하 1자리 |
| Note | 11% + 19% | 두 줄의 머리글은 한 칸으로 병합. 본문만 왼쪽 result와 오른쪽 note로 분할 |

Summary의 전체 판정과 장비별 result는 서로 다른 입력표에서 가져온다. [NanoDrop 계산 규칙](ndu-report.md) · [HTML 템플릿](../reports/qc_body.html) · [CSS](../reports/styles.css)
