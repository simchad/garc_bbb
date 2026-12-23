---
title: Original Sample QC Report 작성 규칙
keywords: [멀티오믹스팀, 원시료 QC, Report 제목절, Summary, RNA, DNA, NanoDrop, NDU, Qubit, TapeStation, TS, Sample Data Table, Total Amount, Note, Cat. No., QC Method, 유의사항]
---

# Original Sample QC Report 작성 규칙

멀티오믹스팀의 보고서는 개별 장비별 QC Report, Original Sample QC Report, Library QC Report, Sequencing Report로 구분한다. 이 문서는 원시료 QC에 적용한다. [전체 작업 지침](../../AGENTS.md) · [실행 방법](../../guides/reports/_structure.md) · [NanoDrop 표 규격](ndu-report.md)

[전체 레이아웃과 Sample Data Table 확대도](report-layout.md)

## 관리번호와 입력 CSV 구분

모든 경로는 저장소 루트 기준이다. 관리번호 폴더 하나에 여러 application을 등록할 수 있다. CSV를 UTF-8로 저장하고, Excel에서는 날짜와 숫자의 원문을 유지하도록 텍스트 형식으로 불러온다. CSV 저장 전에 손실된 앞자리 0은 보고서에서 복원할 수 없다.

| 입력표 | 선택 기준 | 내용 |
|---|---|---|
| [qc_manifest.csv](../../../data/26M000000/qc_manifest.csv) | project_number, platform, application, report | 장비·application·보고서 조합마다 한 행. report는 original sample qc. [파일 선택 규칙](../../guides/reports/_structure.md) |
| [data/M010010/summary_manifest.csv](../../../data/M010010/summary_manifest.csv) | 관리번호, application | 보고서 하나에 한 행. 화면에 표시할 9개 값과 선택용 application을 입력한다. |
| [data/M010010/sample_manifest.csv](../../../data/M010010/sample_manifest.csv) | source_file, measurement_index | 측정별 sample_name, volume_ul, result, note. ndu/sample_manifest.csv가 있으면 해당 파일이 우선이다. |
| [data/platform_manifest.csv](../../../data/platform_manifest.csv) | platform | 공통 장비 정보와 선택한 Cat. No. 장비명당 한 행. |
| [data/platform.csv](../../../data/platform.csv) | platform, Cat. No. | 키트 이름, application 및 세부 application을 제공하는 [장비별 키트 사전](../platform/platform.md). |

## 제목, 로고, Summary 9개 필드

**Report 제목절**은 Summary 위의 구분선을 포함한 모든 상단 영역이다. 머리말 왼쪽 위에 Summary 관리번호 원문을, 오른쪽 위에 `GARCREPORT_V2_261223`을 표시한다. [양쪽 로고](../../guides/reports/logos/README.md) 아래에 간격을 두고 **Original Sample QC Report**를 한 줄로 가운데 정렬한다. 기본 글자 크기는 30pt이며 좁은 화면에서만 폭에 맞춰 줄인다. 보고서 마지막 왼쪽 아래에는 기존 GARC 꼬리말을 유지한다.

Summary 관리번호는 폴더명과 일치하거나 `26-M01-0010`처럼 연도 두 자리와 하이픈을 넣은 표시 형식일 수 있다. 후자는 번호 본체 `M010010`이 폴더명과 일치해야 한다. 같은 application에 해당하는 행이 여러 개면 생성을 중단한다. 표시에는 입력한 관리번호 원문을 유지한다.

1. 관리번호, 연구책임자, 주문일자를 3열로 표시한다.
2. 한 줄 간격 뒤에 인계일, 실험일, 샘플 수, 적합, 확인필요, 부적합을 6열로 표시한다.
3. 날짜와 숫자는 문자열로 유지한다. 빈 값은 —로 표시하며 판정을 자동 산출하지 않는다. Summary 입력표가 없는 기존 관리번호는 관리번호와 NanoDrop 측정일만 채운다.
4. [00_info.md](../../methods/00_info.md)의 안내와 유의사항을 표시한다. 파일 번호는 본문에 표시하지 않는다.

## QC Result of RNA 또는 QC Result of DNA

NanoDrop의 metadata.Application을 우선하고, 없을 때는 qc_manifest.csv의 application으로 결정한다. RNA는 RNA, dsDNA와 ssDNA 및 DNA는 DNA로 표시한다. 두 입력표의 application은 동일하게 기입한다. NanoDrop 측정과 등록 정보가 서로 다르면 확인 후 수정한다.

사용한 장비만 NanoDrop → Qubit → TapeStation 순으로 표시한다. 각 장비의 [Platform Metadata 표](../platform/platform.md)는 첫째 행 4칸, 둘째 행 6칸으로 구성하고 그 아래에 시료 표를 둔다. NanoDrop은 원본에 식별된 모델을 우선한다. 파일명과 USB 내보내기 시각은 결과표 위에 노출하지 않는다.

### Sample Data Table

각 플랫폼 정보 아래에 표시하는 시료별 데이터 표를 **Sample Data Table**이라고 한다. NanoDrop의 Sample Name에는 시료명만 표시하고 날짜와 시각은 생략한다. 원본 농도와 부피를 곱한 Total Amount는 천 단위 쉼표와 소수점 한 자리로 표시한다. Note 머리글은 표 너비의 30%를 사용한다. 하위 머리글 없이 본문에만 왼쪽 판정(result)과 오른쪽 메모(note)를 표시한다.

- NanoDrop은 CSV 또는 [파싱한 JSON](../json/ndu-json.md)을 읽는다. 반복 측정을 보존한다.
- Qubit과 TapeStation은 표시할 열 이름이 첫 행인 UTF-8 결과 CSV를 지원한다. 등록한 열과 행이 그대로 공개되므로 표시용 데이터만 넣는다. 장비 고유의 원본 포맷 변환은 별도 작업이다.

## QC Method 문서 검색과 조합

`reports/methods/[0-9][0-9]_*.md` 중 사용한 플랫폼에 대응하는 파일을 앞 두 자리 순서로 읽는다. [01 NanoDrop](../../methods/01_nanodrop.md), [02 Qubit](../../methods/02_qubit.md), [03 TapeStation](../../methods/03_tapestation.md)이 대상이다. 00_info는 Summary에만 사용하고 04_library는 Library QC용으로 둔다.

- 첫 줄은 `# 01 장비명`, 소제목은 `#### 1. 제목` 형태로 작성한다. 장비 제목에서 파일 번호를 제거하고 본문의 소제목 번호는 사용한 장비 전체에서 연속으로 매긴다.
- `#### 3. 유의사항`처럼 제목이 유의사항인 부분은 일반 번호에서 제외한다. 빈 줄로 구분한 문단을 마지막 유의사항 절에 장비 순서대로 원형 글머리표 하나씩 배치한다. 해당 문단이 없으면 절을 생략한다.

## 생성과 대조

저장소 루트에서 `python main.py M010010`을 실행한다. [생성 결과](../../../output/reports/M010010/original_sample_qc_rna.html)의 관리번호, Summary 9개 값, 선택 장비, 행별 부피, 총량, 판정과 메모를 대조한다. [보고서 로더](../../../mods/qc_report.py), [공통 절 구성](../../../mods/qc_sections.py), [HTML 본문](../../../reports/qc_body.html), [스타일](../../../reports/styles.css)을 수정하면 `python -m unittest discover -s tests`를 실행한다.
