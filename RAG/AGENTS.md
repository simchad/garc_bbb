# QC 보고서 작업 지침

[QC 작업 빠른 참조](quick-cache.md)에서 실행 명령과 작업별 원문을 찾는다. 경로나 명령이 바뀌면 빠른 참조도 갱신한다.

멀티오믹스팀 보고서 유형은 개별 장비별 QC Report(비정기), Original Sample QC Report, Library QC Report, Sequencing Report다. 주로 뒤의 세 종류를 사용한다. [Original Sample QC Report 작성 규칙과 입력표](docs/report/original-sample-qc.md)를 먼저 확인한다.

### 용어와 문서 검색

- **Report 제목절**은 Summary 위 구분선을 포함한 상단 전체 영역이다. 왼쪽 위에 Summary의 관리번호 원문을, 오른쪽 위에 `GARCREPORT_V2_261223`을 표시하고, 양쪽 로고 아래에 간격을 둬 제목을 한 줄로 가운데 정렬한다. 좁은 화면에서는 제목 크기를 줄인다. 왼쪽 아래 꼬리말은 유지한다.
- **Platform Metadata**는 장비별 시료 표 앞에 배치한다. 첫째 행은 Platform과 Protocol name의 항목명·값 4칸, 둘째 행은 Kit, Cat. No., Supplier의 항목명·값 6칸이다. 항목명에만 시료 표 머리글과 같은 배경색을 사용한다. 빈 값은 NA로 표시한다.
- **Sample Data Table**은 각 플랫폼 정보 아래에 표시하는 시료별 데이터 표다. NanoDrop의 Sample Name에는 시료명만 출력한다. Total Amount는 반올림 전 농도와 부피의 곱을 소수점 첫째 자리까지 천 단위 쉼표와 함께 표시한다. Note 머리글은 30%를 유지하고 본문만 result 11%와 note 19%로 나눈다. [전체 레이아웃 도식](docs/report/report-layout.md)을 참조한다.
- [RAG 문서 색인](index.md)은 검색용 사본 목록이다. 원문은 기존 위치에서 수정하고 Markdown 변경 후 `python sync_rag.py`로 사본을 갱신한다. `RAG/` 안의 사본을 직접 편집하지 않는다.

## 1. 관리번호별 데이터 입출력

- 한 보고서에는 한 관리번호의 데이터만 사용한다. 입력은 `data/<관리번호>/`, 출력은 `output/reports/<관리번호>/`에 둔다. 두 폴더명과 메타파일의 `project_number`가 일치하는지 확인한다.
- Summary 표시용 관리번호는 `26-M01-0010`처럼 연도와 하이픈을 포함할 수 있다. 번호 본체가 폴더명 `M010010`과 일치할 때만 연결하고 원문을 표시한다.
- 관리번호 폴더의 `qc_manifest.csv`에는 project_number, platform, application, report 네 열만 두고 조합별로 한 행씩 작성한다. [장비별 경로](guides/reports/_structure.md)에서 해당 관리번호와 application의 측정만 원본 파일명 순으로 읽는다. 관리번호 폴더 밖의 파일은 사용하지 않는다.
- 장비 원본은 장비별 폴더에, 변환본은 `parsed/`에 보관한다. 같은 측정의 원본 CSV와 JSON을 중복 등록하지 않는다. 사용자 입력표와 원본을 보고서 생성 과정에서 덮어쓰지 않는다.
- [Summary 입력표](../data/M010010/summary_manifest.csv)는 관리번호와 application으로 선택하고 날짜 및 숫자를 문자열 그대로 표시한다. 시료별 부피, 판정과 메모는 별도 sample_manifest.csv에서 읽는다. [장비 공통 입력표](../data/platform_manifest.csv)의 platform과 Cat. No.로 [키트 사전](../data/platform.csv)을 조회한다. [조회 규칙](docs/platform/platform.md)을 참조한다.
- 실행 방법과 출력 경로는 [보고서 구조](guides/reports/_structure.md)를 참조한다. 발행본 보존이 필요하면 같은 이름으로 다시 생성하기 전에 기존 파일을 별도 보관한다.

## 2. 관리번호 내 application별 데이터 입출력

`project_number` → `report` → `application` → `platform` 순으로 행을 선택한다. 예를 들어 Qubit은 장비이고 RNA와 library는 application이다. 같은 library라도 Library QC와 Sequencing QC는 별도 결과로 관리한다.

| 구분 | 입력 선택과 출력 규칙 |
|---|---|
| 보고서 종류 | Original Sample QC, Library QC, Sequencing Report와 개별 장비 QC를 구분한다. 현재 Original Sample QC의 `report` 값은 `original sample qc`다. |
| 분석 대상 | `application`으로 RNA, dsDNA, ssDNA, library 등을 구분한다. 장비 데이터에 application이 있으면 일치 여부를 확인한다. |
| 장비와 파일 | 메타파일 행 순서와 파일별 측정 순서를 유지한다. 원본 파일명과 USB 내보내기 시각은 내부 추적용이며 Original Sample QC Report 본문에서 제외한다. |
| 개별 보고서 | 파일명에 보고서 종류와 application을 포함한다. 실행 명령과 출력 경로는 [빠른 참조](quick-cache.md)를 따른다. |

### NanoDrop

- 작업 전 [보고서 규칙](docs/report/ndu-report.md)과 [JSON 필드 매뉴얼](docs/json/ndu-json.md)을 읽는다. 표시 정밀도, 열 너비, USB 내보내기 시각은 보고서 규칙을 따른다.
- `ndu/sample_manifest.csv`가 없으면 관리번호 폴더의 `sample_manifest.csv`를 사용한다. 원본 CSV 파일명과 측정 번호로 행을 찾고 시료명을 대조한다. 원본 파일명의 .csv는 생략 가능하며 장비 기본명 `Sample <측정 번호>`에 한해 입력표 시료명을 사용한다. 입력된 부피, 판정(result)과 메모(note)를 독립적으로 보존한다. 반복 측정을 시료명만으로 합치지 않는다.
- 새 장비의 입력과 출력 규칙은 장비별 문서로 작성해 이 절에서 연결한다. 규칙 변경 시 문서, 구현, 회귀 테스트를 함께 갱신한다.

## 3. 여러 application을 합치는 보고서의 순서와 규칙

다음은 통합 보고서 작성 시 적용할 기본 순서다. 현재 `main.py`는 단일 application의 Original Sample QC를 생성한다.

1. **표지와 Summary**에서 Original Sample QC Report 제목은 가운데 30pt로 표시한다. [양쪽 로고](guides/reports/logos/README.md)를 배치하고 Summary 3열 및 6열 표 다음에 [공통 안내](methods/00_info.md)를 한 번 싣는다.
2. **QC Result**는 Original Sample QC → Library QC → Sequencing Report 순으로 구성한다. 요청 범위에 포함된 단계만 싣는다. Original Sample QC의 절 제목은 NanoDrop application을 기준으로 QC Result of RNA 또는 DNA로 작성하며 NanoDrop이 없으면 메타파일을 따른다.
3. **단계 안의 application**은 사용자가 지정한 순서를 우선한다. 별도 지정이 없으면 `qc_manifest.csv`에 처음 등장한 순서를 따른다. 각 application 아래에서 장비별 결과를 구분한다. Original Sample QC의 기본 장비 순서는 NanoDrop → Qubit → TapeStation이다.
4. **QC Method**는 결과 뒤에 배치한다. 사용한 항목만 [01 NanoDrop](methods/01_nanodrop.md) → [02 Qubit](methods/02_qubit.md) → [03 TapeStation](methods/03_tapestation.md) → [04 Library](methods/04_library.md) 순으로 싣는다. 공통 설명은 한 번만 넣고 application별 차이는 해당 항목에 명시한다.
   사용하지 않은 장비는 결과와 방법에서 모두 생략한다. 파일명 앞 두 자리 숫자로 정렬하고 소제목 번호를 장비 간에 이어서 매긴다. 각 방법의 유의사항은 번호에서 제외하고 마지막에 원형 글머리표로 모은다. 유의사항이 없으면 해당 절을 생략한다.
5. **최종 확인** 시 관리번호, 단계별 파일 목록, 측정 건수와 표시 순서를 입력표와 대조한다. 장비별 측정 건수를 더해 전체 샘플 수로 보고하지 않는다. 미제공 데이터와 미판정 항목을 추정하지 않는다. 통합본은 개별 보고서와 다른 파일명으로 저장한다.

보고서 코드를 수정한 경우 `python -m unittest discover -s tests`로 검증한다.
