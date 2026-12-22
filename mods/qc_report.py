"""Load Original Sample QC measurements and render the shared report body."""

import csv
import json
import os
import re
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from mods.ndu import parse_csv
from mods.ndu_report import attach_samples, build_report_data, fixed
from mods.qc_sections import (PLATFORMS, REPORTS, load_methods, logo, molecule,
                              platform_details, platform_key, read_summary)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def read_run(path):
    if path.suffix.lower() == ".json":
        parsed = json.loads(path.read_text(encoding="utf-8-sig"))
    else:
        parsed = parse_csv(path, model=os.getenv("QC_NANODROP_MODEL"))
    run = build_report_data(parsed)
    if not run["measurements"] or len(run["measurements"]) != run["measurement_count"]:
        raise ValueError(f"{path}: empty run or incorrect measurement_count")
    return run


def project_manifest(project):
    if not project:
        available = list(DATA.glob("*/qc_manifest.csv"))
        if len(available) != 1:
            raise ValueError("Specify QC_PROJECT to select a project folder")
        project = available[0].parent.name
    if not re.fullmatch(r"[\w-]+", project):
        raise ValueError("Invalid project number")
    return DATA / project / "qc_manifest.csv"


def read_table(path):
    """Read a prepared Qubit or TapeStation result table, with display headers."""
    if path.suffix.casefold() != ".csv":
        raise ValueError(f"Expected a prepared CSV table: {path}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        headers = next(reader, [])
        rows = [row for row in reader if any(row)]
    if not headers or not rows or any(len(row) != len(headers) for row in rows):
        raise ValueError(f"Empty or malformed result table: {path}")
    return dict(headers=headers, rows=rows)


def load_report(project=None, application=None, manifest=None, *, single=None):
    tables = {key: [] for key in PLATFORMS}
    runs = tables["nanodrop"]
    folder = None
    if single:
        if project:
            raise ValueError("Choose QC_PROJECT or QC_NANODROP separately")
        runs.append(read_run(Path(single)))
        application = runs[0]["metadata"]["Application"]
    else:
        if manifest is None:
            manifest = project_manifest(project)
            project = manifest.parent.name
        else:
            manifest = Path(manifest)
        with manifest.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            required = {"project_number", "report", "application", "platform", "source"}
            if not required.issubset(reader.fieldnames or []):
                raise ValueError(f"Check manifest columns in {manifest}")
            entries = [row for row in reader
                       if row["report"].strip().casefold() == "original sample qc"]
        projects = {row["project_number"].strip() for row in entries}
        if not project:
            if len(projects) != 1 or "" in projects:
                raise ValueError("Specify QC_PROJECT for Original Sample QC")
            project = projects.pop()

        folder = manifest.parent
        entries = [row for row in entries if row["project_number"].strip() == project]
        if not application:
            apps = {row["application"].strip().casefold() for row in entries if row["source"]}
            if len(apps) > 1 and "rna" not in apps:
                raise ValueError("Specify QC_APPLICATION for this project")
            application = next(iter(apps)) if len(apps) == 1 else "rna"
        seen = set()
        for row in entries:
            if row["application"].strip().casefold() != application.casefold():
                continue
            source = (row["source"] or "").strip()
            if not source:
                continue
            key = platform_key(row["platform"])
            if key not in tables:
                raise ValueError(f"Unsupported QC input: {row['platform']} {source}")
            path = (manifest.parent / source).resolve()
            if not path.is_relative_to(manifest.parent.resolve()):
                raise ValueError(f"Source outside project folder: {source}")
            if path in seen:
                raise ValueError(f"Duplicate QC source: {path}")
            seen.add(path)
            if key != "nanodrop":
                tables[key].append(read_table(path))
                continue
            run = read_run(path)
            raw = run["metadata"]["Application"].strip().casefold()
            if raw != application.casefold() and not (
                    application.casefold() == "dna" and raw in ("ssdna", "dsdna")):
                raise ValueError(f"Application mismatch: {path}")
            runs.append(run)
        if not any(tables.values()):
            raise ValueError(f"No QC files for {project} / {application}")

    samples = None
    if folder and runs:
        samples = folder / "ndu/sample_manifest.csv"
        if not samples.exists():
            samples = folder / "sample_manifest.csv"
    attach_samples(runs, samples)
    rows = [row for run in runs for row in run["measurements"]]
    names = {row["sample_name"].strip() for row in rows}
    dates = sorted({row["measured_at"][:10] for row in rows if row["measured_at"]})
    dates = ", ".join(dates) or "—"
    label = molecule(runs[0]["metadata"]["Application"] if runs else application)
    return dict(project=project or "—", application=label, selected_application=application,
                runs=runs, count=len(rows), name_count=len(names - {""}),
                dates=dates, summary=read_summary(folder, project, application, dates),
                platforms=platform_details(DATA / "platform_manifest.csv", tables))


def render_body(data):
    env = Environment(loader=FileSystemLoader(REPORTS), autoescape=True,
                      undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True)
    env.filters["fixed"] = fixed
    sections = load_methods({p["key"] for p in data["platforms"]})
    return env.get_template("qc_body.html").render(data, **sections, logo=logo)


def styles():
    return (REPORTS / "styles.css").read_text(encoding="utf-8")


def render_html(data):
    return ('<!doctype html><html lang="ko"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>Original Sample QC Report</title><style>{styles()}</style>'
            f'<body>{render_body(data)}</body></html>\n')
