"""Discover measurements within one Original Sample QC project."""
import json
import os

from mods.ndu import parse_csv, read_export


def matches_application(raw, selected):
    raw, selected = raw.strip().casefold(), selected.casefold()
    return raw == selected or (selected == "dna" and raw in ("ssdna", "dsdna"))


def _inside(root, path):
    if not path.resolve().is_relative_to(root):
        raise ValueError(f"Source outside project folder: {path}")
    return path


def _exports(root):
    folder = _inside(root, root / "ndu")
    for path in sorted(folder.glob("*"), key=lambda p: p.name.casefold()):
        if path.suffix.lower() != ".csv" or path.name.lower().endswith("_manifest.csv"):
            continue
        if not _inside(root, path).is_file():
            continue
        try:
            export = read_export(path)
        except (UnicodeError, ValueError):
            continue  # Not a NanoDrop UTF-16 measurement table.
        yield path, export


def table_paths(root, key, application):
    folder = "ts" if key == "tapestation" else "qubit"
    directory = _inside(root, root / folder / application.casefold())
    for path in sorted(directory.glob("*"), key=lambda p: p.name.casefold()):
        if path.suffix.lower() == ".csv" and not path.name.lower().endswith("_manifest.csv"):
            if _inside(root, path).is_file():
                yield path


def nanodrop_data(root, application):
    parsed = _inside(root, root / "parsed")
    selected = {}
    for path in sorted(parsed.glob("*"), key=lambda p: p.name.casefold()):
        if path.suffix.lower() != ".json" or not _inside(root, path).is_file():
            continue
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict) or "source_file" not in data or "measurements" not in data:
            continue
        if not matches_application(data["metadata"]["Application"], application):
            continue
        name = data["source_file"].casefold()
        if name in selected:
            raise ValueError(f"Duplicate NanoDrop measurement: {path}")
        selected[name] = (path, data)

    for path, export in _exports(root):
        if not matches_application(export[0].get("Application", ""), application):
            continue
        name = path.name.casefold()
        if name in selected:
            continue
        target = _inside(root, parsed / path.with_suffix(".json").name)
        data = parse_csv(path, model=os.getenv("QC_NANODROP_MODEL"), export=export)
        if not data["measurements"]:
            raise ValueError(f"Empty NanoDrop export: {path}")
        content = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)
        parsed.mkdir(exist_ok=True)
        with target.open("x", encoding="utf-8") as stream:
            stream.write(content)
        selected[name] = (target, data)

    for name in sorted(selected):
        yield selected[name]
