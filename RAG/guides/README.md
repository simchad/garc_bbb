# garc_meets_bibimbap
garc multiomics core meets gamasot bibimbap pipeline. "Ma, Su Kka Mu Ra Ma"

# Aim
- LIMS for GARC
- End-to-end for GARC

## RAG 문서

[분류별 문서 색인](../index.md) · 원문 Markdown을 수정한 뒤 저장소 루트에서 `python sync_rag.py`로 검색용 사본을 갱신한다.

## Original Sample QC

[보고서 레이아웃 도식](../docs/report/report-layout.md)

[작성 규칙과 입력표](../docs/report/original-sample-qc.md) · [M010010 보고서](../../output/reports/M010010/original_sample_qc_rna.html)

[메타파일](../../data/26M000000/qc_manifest.csv)에 관리번호, 장비, application, 보고서 종류를 적고 NanoDrop 원본 CSV를 `ndu/`에 넣는다. 저장소 루트에서 `python main.py 26M000000`을 실행한다. [장비별 경로 및 Quarto 실행 방법](reports/_structure.md)
