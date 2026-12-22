"""Shared content for the Original Sample QC HTML and Quarto entry points."""

import base64
import csv
import re
from pathlib import Path

from markdown_it import MarkdownIt
from markupsafe import Markup

REPORTS = Path(__file__).resolve().parents[1] / "reports"
FIELDS = ("관리번호", "연구책임자", "주문일자", "인계일", "실험일", "샘플 수", "적합", "확인필요", "부적합")
PLATFORMS = {"nanodrop": "NanoDrop", "qubit": "Qubit", "tapestation": "TapeStation"}
MARKDOWN = MarkdownIt("commonmark", {"html": False})


def platform_key(value):
    key = value.strip().casefold()
    return {"ndu": "nanodrop", "ts": "tapestation", "qbt4": "qubit"}.get(key, key)


def molecule(value):
    key = value.strip().casefold()
    if key in ("dsdna", "ssdna", "dna"):
        return "DNA"
    if key == "rna":
        return "RNA"
    raise ValueError(f"Expected RNA or DNA application, got {value!r}")


def matches_project(display_id, project):
    if display_id == project:
        return True
    match = re.fullmatch(r"[0-9]{2}-(M[0-9]{2})-([0-9]{4})", display_id)
    return bool(match and match[1] + match[2] == project)


def read_summary(folder, project, application, dates):
    path = folder / "summary_manifest.csv" if folder else None
    values = {"관리번호": project, "실험일": dates}
    if path and path.exists():
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            if not set(FIELDS + ("application",)).issubset(reader.fieldnames or []):
                raise ValueError(f"Invalid Summary columns in {path}")
            rows = [row for row in reader if matches_project(row["관리번호"], project)
                    and row["application"].strip().casefold() == application.casefold()]
        if len(rows) != 1:
            raise ValueError(f"Expected one Summary for {project} / {application} in {path}")
        values = rows[0]
    return [(field, values.get(field) or "—") for field in FIELDS]


def metadata_rows(path):
    if not path.exists():
        return
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for raw in csv.DictReader(stream):
            row = {}
            for name, value in raw.items():
                value = (value or "").strip()
                row[name.strip().casefold()] = "" if value.upper() in ("NA", "N/A") else value
            row["platform"] = platform_key(row["platform"])
            row["catalog"] = row.get("cat. no.") or row.get("catalog", "")
            yield row


def platform_details(path, active):
    catalog = {}
    for entry in metadata_rows(path.with_name("platform.csv")):
        pair = (entry["platform"], entry["catalog"].casefold())
        if not pair[1] or pair in catalog:
            raise ValueError(f"Missing or duplicate Cat. No. in platform.csv: {pair}")
        catalog[pair] = entry
    details = {}
    for row in metadata_rows(path):
        key = row["platform"]
        if key in details:
            raise ValueError(f"Duplicate platform in {path}: {key}")
        details[key] = row
    result = []
    for key, label in PLATFORMS.items():
        if not active[key]:
            continue
        row = details.get(key, {})
        title = row.get("model") or label
        if key == "nanodrop":
            instruments = list(dict.fromkeys(run["instrument"] for run in active[key]))
            if instruments != ["NanoDrop (unknown model)"]:
                title = " / ".join(instruments)
        number = row.get("catalog")
        if number:
            kit = catalog.get((key, number.casefold()))
            if kit is None:
                raise ValueError(f"Unknown Cat. No. in platform.csv: {key} / {number}")
            row = {**row, **kit}
        info = {field: row.get(field) or "NA" for field in
                ("protocol", "kit", "catalog", "supplier", "application", "sub_application")}
        if key == "nanodrop":
            if title == "NanoDrop UltraC":
                title = "NanoDrop Ultra C"
            if info["supplier"] == "Thermo Fisher Scientific":
                info["supplier"] = "Thermo"
        result.append(dict(key=key, title=title, info=info, tables=active[key]))
    return result


def logo(side):
    path = REPORTS / "logos" / f"{side}.png"
    if not path.is_file():
        path = REPORTS.parent / "data" / {"left": "logo.png", "right": "rogo.png"}[side]
    if path.is_file():
        return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")
    return None


def load_methods(platforms):
    """Number subsections across platforms and collect cautions at the end."""
    folder = REPORTS / "methods"
    info = (folder / "00_info.md").read_text(encoding="utf-8-sig")
    info = re.sub(r"^#\s+00\s+", "### ", info)
    methods, notes = [], []
    number = 0
    for path in sorted(folder.glob("[0-9][0-9]_*.md")):
        key = platform_key(path.stem[3:])
        if key not in platforms:
            continue
        text = path.read_text(encoding="utf-8-sig")
        title, _, body = text.partition("\n")
        title = re.sub(r"^#\s+(?:\d{2}\s+)?", "", title)
        parts = re.split(r"^#{2,6}[ \t]+(?:\d+[.)]\s*)?(.+)$", body, flags=re.M)
        blocks = [parts[0]]
        for heading, content in zip(parts[1::2], parts[2::2]):
            if heading.strip() == "유의사항":
                for paragraph in re.split(r"\n\s*\n", content.strip()):
                    if paragraph.strip():
                        notes.append(Markup(MARKDOWN.render(paragraph)))
                continue
            number += 1
            blocks.append(f"#### {number}. {heading}\n\n{content.strip()}")
        methods.append(dict(title=title, body=Markup(MARKDOWN.render("\n\n".join(blocks)))))
    return dict(info=Markup(MARKDOWN.render(info)), methods=methods, notes=notes)
