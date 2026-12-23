# NanoDrop CSV → JSON 필드 매뉴얼

[파서](../../../mods/ndu.py) · [검증한 RNA JSON](../../../data/M010001/parsed/RNA%202026_11_09%2004_38_06%20PM_20261109165516.json) · 스키마 1.0

NanoDrop UltraC의 RNA 내보내기 파일 1개를 기준으로 작성했다. 13개 측정 행 모두 같은 9개 키를 가진다. 아래 표는 현재 JSON의 구조이며, 리포트에 넘길 항목은 5절에서 정의한다.

## 1. 파일 단위 — 최상위 8개

| 키 | JSON 타입 | 예시 및 의미 |
|---|---|---|
| `schema_version` | 문자열 | `"1.0"` — 파서 출력 형식의 버전 |
| `instrument` | 문자열 | NanoDrop UltraC — 시리얼 접두사 NUC로 식별한 모델 |
| `application` | 문자열 | RNA — 표준화한 이름(dsDNA, ssDNA, RNA) |
| `source_file` | 문자열 | 원본 CSV 파일명(경로 제외) |
| `metadata` | 객체 | 장비에서 내보낸 파일 정보. 아래 2절 참조 |
| `wavelength_nm` | 숫자 배열 | 공통 파장 축. 이 파일은 220~350 nm, 0.5 nm 간격, 261개 |
| `measurement_count` | 정수 | 13 — 측정 행 수. 시료명 중복을 제거하지 않음 |
| `measurements` | 객체 배열 | 원본 측정 순서대로 한 행에 객체 하나. 아래 3절 참조 |

## 2. 장비 정보 — metadata 내부 3개

원본 키의 대소문자와 공백을 유지한다. 예: `data["metadata"]["Serial Number"]`.

| 키 | JSON 타입 | 값 및 의미 |
|---|---|---|
| `Application` | 문자열 | RNA — 장비에 기록된 원문 |
| `Serial Number` | 문자열 | NUC2501049 — 개별 장비 식별 번호 |
| `User Name` | 문자열 | Instrument — 장비 사용자명 |

## 3. 측정 단위 — measurements[] 내부 9개

예시는 첫 측정 행이다. 미전달 항목도 원본 JSON에 보존한다.

| 키 | JSON 타입 | 예시 | 의미 | 리포트 |
|---|---|---|---|---|
| `measurement_index` | 정수 | 1 | CSV의 # 열. 파일 안에서 측정 행을 구분하는 번호 | 전달 |
| `measured_at` | 문자열 | 2026-11-09T16:38:00 | 측정 일시. 월/일/연도 뒤의 24시간제 또는 12시간제(AM/PM) 시각을 읽는다. 초가 없으면 00으로 기록하며 시간대 정보는 없다. | 전달 |
| `sample_name` | 문자열 | `"1.00E+06"` | 시료명. 숫자로 변환하지 않고 원문 유지 | 전달 |
| `concentration_ng_ul` | 숫자 | 352.19 | 농도(ng/µL) | 전달 |
| `a260_a280` | 숫자 | 2.155 | A260/A280 흡광도 비율 | 전달 |
| `a260_a230` | 숫자 | 2.115 | A260/A230 흡광도 비율 | 전달 |
| `a260` | 숫자 | 8.805 | 260 nm 흡광도 | 미전달 |
| `a280` | 숫자 | 4.086 | 280 nm 흡광도 | 미전달 |
| `spectrum_absorbance` | 숫자 배열 | 5.823, 5.629, 5.45, … | 해당 행의 파장별 흡광도 261개 | 미전달 |

빈 농도·비율·흡광도 값은 0이 아니라 `null`로 저장한다. 스펙트럼 배열의 개별 값도 마찬가지다.

## 4. 리포트에서 읽는 법

- **행 번호와 건수:** 이 파일은 번호가 1~13으로 연속이라 마지막 번호와 총 건수가 같다. 총 건수는 `measurement_count`를 사용한다. 번호는 다른 파일에서 다시 시작할 수 있다.
- **반복 측정:** 측정 13건, 공백을 정리한 서로 다른 비어 있지 않은 시료명 8개다. 같은 이름의 행을 자동으로 합치지 않는다. 이름 수만으로 실제 시료 수를 확정할 수 없다.
- **스펙트럼:** 같은 위치의 파장과 흡광도를 짝짓는다. 예를 들어 `wavelength_nm[0]`은 220 nm이고 `measurements[0].spectrum_absorbance[0]`은 5.823이다.
- **선택 키:** 다른 CSV에 추가 열이 있으면 파서가 `measurements[].extra_fields` 객체에 원문을 저장할 수 있다. 이번 JSON에는 없으므로 위 9개에 포함하지 않았다.

## 5. 리포트용 dict

[build_report_data](../../../mods/ndu_report.py)는 파싱한 JSON 객체에서 다음 키만 복사한다. 별도 파일을 쓰거나 pandas로 변환하지 않는다.

- 최상위(02, 04, 07, 08): `instrument`, `source_file`, `measurement_count`, `measurements`
- 중첩 객체(09): `metadata` 아래의 `Application`만 사용한다. 최상위 `application`은 제외한다.
- 측정 행(12~17): 3절의 전달 항목 6개. 행 순서, 반복 측정, 결측값을 유지한다.

측정 일시는 내부 참조용으로 유지하며 Sample Name에는 시료명만 표시한다. 보고서 생성 시 입력표의 부피로 Total Amount를 계산하고 result와 note를 별개로 표시한다. 이 값은 원본 JSON에 추가하지 않는다. [Sample Data Table 규칙](../report/ndu-report.md)을 참조한다.

```python
import json
from pathlib import Path
from mods.ndu_report import build_report_data

parsed = json.loads(Path("data/M010001/parsed/example.json").read_text(encoding="utf-8"))
report = build_report_data(parsed)
print(report["metadata"]["Application"], report["measurement_count"])
```

예제 경로는 실제 파일명으로 바꾼다. [통합 리포트](../../../reports/qc_report.qmd)는 [관리번호별 메타파일](../../../data/26M000000/qc_manifest.csv)에 지정한 NanoDrop application의 측정을 원본 파일명 순으로 읽는다. [실행 방법](../../guides/reports/_structure.md)을 참고한다.
