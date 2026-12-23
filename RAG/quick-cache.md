---
project: garc_bbb
report: Original Sample QC
version: GARCREPORT_V2_261223
render: "python main.py <project> --application <app>"
input: "data/<project>/qc_manifest.csv"
output: "output/reports/<project>/original_sample_qc_<app>.html"
select: [project_number, report, application, platform]
platform_order: [nanodrop, qubit, tapestation]
test: "python -m unittest discover -s tests"
sync: "python sync_rag.py"
verify: "python sync_rag.py --check"
---

# QC 작업 빠른 참조

저장소 루트에서 실행한다. `<project>`는 입력 폴더명과 일치하는 관리번호, `<app>`은 등록된 application이다. 출력 파일명은 소문자다. 실행 전 기존 발행본 덮어쓰기 여부를 확인한다.

| 작업 | 확인할 원문과 핵심 규칙 |
|---|---|
| 파일 선택 | [4열 입력표와 경로](guides/reports/_structure.md) · NanoDrop은 ndu/와 parsed/, Qubit은 qubit/응용명/, TapeStation은 ts/응용명/에서 찾는다. |
| Summary | `summary_manifest.csv`의 표시 문자열을 보존한다. 장비별 판정으로 전체 판정을 추정하지 않는다. |
| NanoDrop | [JSON](docs/json/ndu-json.md) · [시료 표](docs/report/ndu-report.md) · `ndu/sample_manifest.csv` 우선, 없으면 관리번호 폴더의 동명 파일. 원본명과 측정 번호로 연결하고 반복 측정을 유지한다. |
| Qubit · TS | 표시용 CSV를 지원한다. 장비 원본 파서는 미구현이다. [키트 사전](docs/platform/platform.md)은 platform과 Cat. No.로 조회한다. |
| 화면 · 방법 | [배치도](docs/report/report-layout.md) · `reports/qc_body.html`, `reports/styles.css`, `reports/methods/*.md`가 원본이다. 사용한 장비만 표시한다. |

변경 전 [AGENTS.md](AGENTS.md)와 해당 원문을 확인한다. Markdown 수정 후 RAG를 동기화한다. 검색용 사본은 직접 편집하지 않는다. Git에 포함할 파일은 [.gitignore](../.gitignore)와 실제 추적 상태를 함께 확인한다.
