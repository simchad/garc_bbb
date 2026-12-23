"""Select reporting fields from a parsed NanoDrop JSON object."""

import csv
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

MEASUREMENT_KEYS = (
    "measurement_index", "measured_at", "sample_name",
    "concentration_ng_ul", "a260_a280", "a260_a230",
)


def build_report_data(parsed):
    """Preserve acquisition order and repeats without changing the source."""
    return {
        "instrument": parsed["instrument"],
        "source_file": parsed["source_file"],
        "measurement_count": parsed["measurement_count"],
        "metadata": {"Application": parsed["metadata"]["Application"]},
        "measurements": [
            {key: row[key] for key in MEASUREMENT_KEYS}
            for row in parsed["measurements"]
        ],
    }


SAMPLE_FIELDS = ("source_file", "measurement_index", "sample_name", "volume_ul", "result", "note")


def export_time(filename):
    match = re.search(r"_(\d{14})\.csv$", filename, re.I)
    if match:
        try:
            return datetime.strptime(match[1], "%Y%m%d%H%M%S").isoformat(sep=" ")
        except ValueError:
            pass
    return None


def _sample_source_key(filename):
    return filename[:-4] if filename.casefold().endswith(".csv") else filename


def fixed(value, places, *, group=False):
    if value is None:
        return "—"
    rounded = Decimal(str(value)).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    return format(rounded, ",f" if group else "f")


def create_sample_manifest(path, runs):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(SAMPLE_FIELDS)
        for run in runs:
            for row in run["measurements"]:
                writer.writerow([run["source_file"], row["measurement_index"],
                                 row["sample_name"], "", "", ""])


def attach_samples(runs, path=None):
    rows = {}
    for run in runs:
        run["exported_at"] = export_time(run["source_file"])
        for row in run["measurements"]:
            key = (_sample_source_key(run["source_file"]), row["measurement_index"])
            if key in rows:
                raise ValueError(f"Duplicate NanoDrop measurement: {key}")
            rows[key] = row
            row.update(volume_ul="", result="", note="", total_amount_ng=None)
    if path is None or not path.exists():
        return

    sources = {name for name, _ in rows}
    selected = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fields = set(reader.fieldnames or [])
        if not set(SAMPLE_FIELDS[:4]) <= fields or not fields.intersection({"note", "result"}):
            raise ValueError(f"Expected {SAMPLE_FIELDS} in {path}")
        for item in reader:
            source = _sample_source_key(item["source_file"])
            if source not in sources:  # Other applications can share this manifest.
                continue
            try:
                key = (source, int(item["measurement_index"]))
                volume = (item["volume_ul"] or "").strip()
                if volume and (not Decimal(volume).is_finite() or Decimal(volume) < 0):
                    raise ValueError
            except (InvalidOperation, ValueError, TypeError) as exc:
                raise ValueError(f"{path}:{reader.line_num}: invalid index or volume_ul") from exc
            if key in selected or key not in rows:
                raise ValueError(f"{path}:{reader.line_num}: duplicate or mismatched sample {key}")
            row = selected[key] = rows[key]
            name = item["sample_name"]
            if name != row["sample_name"]:
                if row["sample_name"] != f"Sample {key[1]}" or not (name or "").strip():
                    raise ValueError(f"{path}:{reader.line_num}: mismatched sample {key}")
                row["sample_name"] = name
            row.update(volume_ul=volume, result=(item.get("result") or "").strip(),
                       note=(item.get("note") or "").strip())
            if volume and row["concentration_ng_ul"] is not None:
                row["total_amount_ng"] = Decimal(str(row["concentration_ng_ul"])) * Decimal(volume)
    return list(selected.values())
