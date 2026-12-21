"""Select reporting fields from a parsed NanoDrop JSON object."""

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
