# 관리번호별 Original Sample QC

[Original Sample QC Report 작성 규칙 및 Summary 입력표](../../docs/report/original-sample-qc.md) · [NanoDrop 입력표 작성 및 표시 규칙](../../docs/report/ndu-report.md)

[qc_manifest.csv](../../../data/M010001/qc_manifest.csv)는 UTF-8 CSV다. M010001은 예제 관리번호이며 실제 의뢰 정보에 맞게 바꾼다. NanoDrop 측정 파일 하나당 한 줄을 등록한다.

| project_number | platform | application | report | source |
|---|---|---|---|---|
| M010001 | nanodrop | rna | original sample qc | parsed/run1.json |
| M010001 | nanodrop | rna | original sample qc | parsed/run2.json |

- 새 관리번호마다 `data/<관리번호>/`에 `qc_manifest.csv`, `ndu/`(원본), `parsed/`(JSON)를 둔다. 폴더명과 project_number를 일치시킨다. HTML 생성 시 같은 이름의 출력 폴더가 자동으로 생긴다.
- source에는 해당 관리번호 폴더 안의 파일만 지정한다. 위 경로는 메타파일 기준 상대 경로다. 쉼표가 포함된 경로는 큰따옴표로 감싼다.
- 같은 관리번호, application, report에 속한 파일을 등록 순으로 각각 표시한다. 파일 내 측정 번호와 반복 측정을 유지한다. 같은 경로의 중복 등록은 오류다.
- CSV는 `mods.ndu.csv_to_json`으로 먼저 변환하거나 직접 등록할 수 있다. 직접 등록하면 메모리에서 파싱한다. 같은 측정의 CSV와 JSON을 동시에 등록하면 중복 집계되므로 한쪽만 등록한다.
- 사용하지 않은 장비는 행을 생략하거나 source를 비운다. Qubit과 TS는 표시용 CSV만 지원한다. Library QC와 Sequencing Report 행은 현재 출력에서 제외한다.

## 실행

저장소 루트에서 Python, Jinja2, markdown-it-py를 사용한다.

```powershell
python main.py M010001
python main.py M010002 --application dsDNA
```

두 번째 명령은 해당 관리번호와 dsDNA 파일을 등록한 경우의 예다. 출력 경로는 `output/reports/<관리번호>/original_sample_qc_<application>.html`이다. 같은 조합을 다시 실행하면 해당 파일을 갱신한다.

Quarto와 Jupyter가 설치된 경우 공용 미리보기를 만들 수 있다.

```powershell
$env:QC_PROJECT = "M010001"
$env:QC_APPLICATION = "rna"
quarto render reports/qc_report.qmd --to html
if ($LASTEXITCODE -eq 0) {
    $folder = New-Item -ItemType Directory -Force -Path "output/reports/$env:QC_PROJECT"
    Move-Item -LiteralPath output/reports/qc_report.html -Destination $folder.FullName -Force
}
```

위 명령은 Quarto의 임시 출력을 `output/reports/<관리번호>/qc_report.html`로 옮긴다. application이 하나면 자동 선택하고, 여러 개이면 RNA를 우선한다. 여러 개에 RNA가 없으면 application을 지정한다. 단일 파일 미리보기는 QC_PROJECT를 해제하고 QC_NANODROP에 JSON 또는 CSV 경로를 설정한다. 이때 관리번호는 비어 있다.

## 편집 위치

- [mods/qc_report.py](../../../mods/qc_report.py)에서 파일 선택과 집계를 처리한다.
- [qc_body.html](../../../reports/qc_body.html)과 [styles.css](../../../reports/styles.css)를 Python과 Quarto가 공유한다. 기존 blocks 폴더의 QMD 조각은 현재 통합 보고서에서 사용하지 않는다.
- [ndu.qmd](../../../reports/ndu.qmd)는 원본 JSON 확인용이다.

## 공통 QC Method

[공통 안내](../../methods/00_info.md)는 Summary에 둔다. [NanoDrop](../../methods/01_nanodrop.md), [Qubit](../../methods/02_qubit.md), [TapeStation](../../methods/03_tapestation.md) 중 사용한 장비의 본문을 번호순으로 표시하고 유의사항은 끝에 모은다. [Library](../../methods/04_library.md)는 Library QC용이다.

생성된 HTML에는 당시 문구가 포함된다. 원문 수정 후 다시 생성하면 새 문구가 반영된다. 과거 발행본을 유지하려면 재생성 전에 별도 파일명으로 보관한다.
