# NanoDrop 보고서 규칙

## 관리번호별 입력

`data/<관리번호>/qc_manifest.csv`는 보고서에 포함할 장비와 application을 정한다. 원본 CSV와 장비 파일은 `ndu/`, 변환한 JSON은 `parsed/`에 둔다. `ndu/sample_manifest.csv`가 없으면 관리번호 폴더의 [sample_manifest.csv](../../../data/M010010/sample_manifest.csv)를 읽는다. 이 입력표는 장비 측정 파일 목록에서 제외한다. [Summary와 장비 정보](original-sample-qc.md)는 별도 입력표에서 관리한다.

원본 CSV를 `ndu/`에 두고 Original Sample QC의 NanoDrop 행에 application을 지정한 뒤 `python main.py 26M010005`를 실행한다. 일치하는 측정을 원본 파일명 순으로 읽으며 JSON이 없으면 `parsed/`에 생성한다. 같은 원본 파일명의 기존 JSON은 재사용하고 JSON만 있는 측정도 포함한다. 추가 측정은 별도 파일명으로 저장한다. 보고서 생성 중 입력표는 변경하지 않는다.

새 관리번호는 QC 메타파일 등록 후 `python main.py M010001 --init-samples`처럼 실행한다. 선택한 application의 측정 행을 UTF-8 CSV로 생성한다. 기존 파일은 덮어쓰지 않는다. 이후 추가 측정은 같은 형식으로 행을 추가한다. [예제 입력표](../../../data/M010001/ndu/sample_manifest.csv)를 참고한다.

| 열 | 입력 규칙 |
|---|---|
| source_file | JSON의 source_file과 동일한 원본 CSV 파일명. .csv 확장자는 생략 가능 |
| measurement_index | 원본의 # 번호. 파일마다 다시 시작할 수 있음 |
| sample_name | 원본과 대조한다. 파일명과 측정 번호가 일치하고 장비명이 정확히 Sample 뒤에 공백과 해당 측정 번호가 붙은 형태(예: Sample 1)이면 입력표의 비어 있지 않은 시료명을 사용한다. Excel에서 텍스트로 불러와 1.00E+06 등의 표기 유지 |
| volume_ul | 사용자가 입력하는 부피(µL). 단위 없이 0 이상 숫자 또는 빈칸 |
| result | 장비별 판정. Note 머리글 아래 왼쪽 값 |
| note | 판정 사유 또는 메모. Note 머리글 아래 오른쪽 값 |

앞 세 열은 유지하고 마지막 세 열만 편집한다. 원본 파일명과 측정 번호의 조합으로 연결한다. 선택된 파일의 중복 키, 존재하지 않는 번호, 시료명 불일치는 오류로 처리한다. 선택되지 않은 파일의 행은 건너뛴다. 단일 파일 미리보기(QC_NANODROP)는 관리번호별 입력표를 읽지 않는다.

## NanoDrop Sample Data Table

- 일반적인 파일명은 `[application] yyyy_mm_dd hh_mm_ss PM_yyyymmddhhmmss.csv`이다. 마지막 밑줄 뒤 14자리는 USB 내보내기 시각이다. 원본 파일명, 내보내기 시각과 measured_at은 시료 표에서 숨긴다. Sample Name에는 시료명만 표시한다. Summary 실험일은 summary_manifest.csv 입력값을 우선한다.
- A260/A280과 A260/A230은 소수점 이하 3자리, Spectrometer 농도(ng/µL)는 1자리까지 반올림하고 끝자리 0도 표시한다. 원본 JSON의 정밀도는 유지한다.
- Vol., result, note는 시료 입력표에서 각각 읽는다. 구형 입력표에 result 또는 note만 있으면 해당 위치에만 표시한다. 빈 값은 —로 표시한다. 요약 판정 건수는 Summary 입력표를 사용한다.
- Total Amount [ng] = 원본 Spectrometer Conc. [ng/µL] × Vol. [µL]. 중간 반올림 없이 계산한 뒤 소수점 첫째 자리로 반올림하고 천 단위마다 쉼표를 넣는다. 예를 들어 362.62 × 20은 7,252.4 ng이다. 농도 또는 부피가 없으면 —, 값이 0이면 0.0이다.
- 열 너비는 # 4%, Sample Name 14%, 순도 각 9%, 농도 14%, Vol. 7%, Total Amount 13%, Note 30%다. Note 머리글은 하나로 유지하고 본문만 result 11%와 note 19%로 나눈다. [표 확대도](report-layout.md)를 참조한다.

입력표 저장 후 `python main.py M010001`을 실행하면 `output/reports/M010001/original_sample_qc_rna.html`을 갱신한다.

## 구현 위치

[입력 연결과 숫자 형식](../../../mods/ndu_report.py) · [표 구성](../../../reports/qc_body.html) · [열 너비](../../../reports/styles.css) · [회귀 테스트](../../../tests/test_qc_report.py)

## 여러 파일의 재측정 결과 표시

같은 application의 NanoDrop 측정 파일이 여러 개이고 입력표에 일치하는 행이 있으면, 입력표에 지정한 측정만 행 순서대로 한 표에 표시한다. source_file과 measurement_index로 원본 측정을 찾고 표의 #은 1부터 다시 매긴다. 추가 측정을 포함하려면 입력표에 해당 행을 추가한다.

26M010005 RNA 판정은 두 비율 중 하나라도 2.3을 초과하면 부적합으로 우선 분류한다. 그 외에는 260/280 ≥ 1.8이고 260/230 ≥ 1.7이면 적합, 나머지는 확인필요다. 부적합 사유는 note에 기록하고 판정별 건수는 Summary 입력표에 반영한다.
