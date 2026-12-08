# Note



## Tree
- ndu 관련 문구 수성시 blocks/ndu/ 만 설정
- Quarto의 include 는 다른 amd 내용을 현재 문서 복사해서 삽입하는 것과 동일하게 동작함.
- 따라서, 각 qmd 블록은 yaml 헤더 없이 작성 후, python 변수도 메인 문서와 공유 가능


GARC_bibimbap/
│  _quarto.yml
│  main.py
│  README.md
│  LICENSE
├─data/
├─mods/
├─reports/
│  │  qc_report.qmd
│  │  styles.css
│  │
│  └─blocks/
│      │  _summary.qmd
│      │
│      ├─ndu/
│      │     _result.qmd
│      │     _method.qmd
│      │
│      ├─qbt4/
│      │     _result.qmd
│      │     _method.qmd
│      │
│      └─ts/
│            _result.qmd
│            _method.qmd
│
└─output/

# reports/qc_report.qmd
---
title: "Original Sample QC: RNA"
jupyter: python3
---

```{python}
import pandas as pd
from pathlib import Path
import json
```

{{< include blocks/_summary.qmd >}}

## QC Result of RNA

{{< include blocks/ndu/_result.qmd >}}

{{< include blocks/qbt4/_result.qmd >}}

## QC Method

{{< include blocks/ndu/_method.qmd >}}

{{< include blocks/qbt4/_method.qmd >}}


