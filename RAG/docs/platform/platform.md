# 플랫폼 메타데이터와 Cat. No. 조회

Original Sample QC Report의 장비 정보는 [platform_manifest.csv](../../../data/platform_manifest.csv)와 [platform.csv](../../../data/platform.csv)를 연결해서 만든다. [장비 목록](../../../data/26M000000/qc_manifest.csv)에 포함되고 측정 데이터가 있는 플랫폼만 표시한다.

## 장비 공통 입력표

`data/platform_manifest.csv`에는 장비별 한 행을 둔다. platform과 model, supplier, Protocol, Kit, Cat. No.를 입력한다. 카탈로그 번호가 없으면 빈칸 또는 NA로 둔다. 이때는 사전 조회를 건너뛴다.

## Platform Metadata 표

각 장비의 Sample Data Table 위에 2행 표를 한 번 표시한다. 항목명은 시료 표의 머리글과 같은 배경색을 쓰고 값은 흰색 바탕에 표시한다. 빈칸, NA, N/A는 모두 NA로 표시한다.

- 첫째 행은 Platform, 모델명, Protocol name, 프로토콜명 순이다. 두 값 셀을 각각 두 열에 걸쳐 배치하여 총 4칸으로 만든다.
- 둘째 행은 Kit, 키트명, Cat. No., 카탈로그 번호, Supplier, 공급사 순으로 총 6칸이다.
- NanoDrop 표에서 NanoDrop UltraC는 NanoDrop Ultra C로, Thermo Fisher Scientific은 Thermo로 표시한다. 원본 입력은 그대로 둔다.

## 플랫폼별 키트 사전

`data/platform.csv`는 같은 플랫폼에 여러 키트를 등록할 수 있다. 헤더와 예시는 다음과 같다.

| platform | Cat. No. | kit | application | sub_application |
|---|---|---|---|---|
| qubit | Q10211 | RNA Broad Range | RNA | BR |

- platform과 Cat. No.의 조합이 조회 키다. 영문 대소문자는 구분하지 않으며 카탈로그 번호의 앞자리 0은 유지한다. NDU는 nanodrop, QBT4는 qubit, TS는 tapestation으로 연결한다.
- kit는 보고서에 표시할 키트명, application은 분석 대상, sub_application은 세부 분석 분류다. 두 분류는 조회용으로 보존하고 표에는 별도 열을 추가하지 않는다.
- 새 키트는 사전에 먼저 등록한 뒤 장비 공통 입력표에서 해당 번호를 선택한다. 일치하는 키트가 있으면 사전의 kit가 장비 공통 입력표의 Kit보다 우선한다.
- 사전에 같은 조합이 중복되거나 사용 중인 번호를 찾지 못하면 보고서 생성을 중단하고 해당 번호를 알린다.

[Original Sample QC 작성 규칙](../report/original-sample-qc.md) · [조회 코드](../../../mods/qc_sections.py)
