"""NanoDrop absorbance CSV -> JSON (UTF-16, tab-delimited). No NDU decoding.

Metadata: serial number, user, application and other exported fields.
Measurements: sample name, timestamp, concentration, purity and absorbance.
Spectrum: wavelength_nm and aligned spectrum_absorbance per measurement.

Only UltraC RNA has been checked against a real export. Other profiles require
the same layout. Identify the device by its exported serial number.
"""

import csv
import io
import json
import math
from datetime import datetime
from pathlib import Path


# Only prefixes confirmed by the core belong here.
SERIAL_PREFIXES = {"NUC": "NanoDrop UltraC"}

# Names identify the instrument, not a guarantee of export compatibility.
MODELS = (
    "NanoDrop Ultra", "NanoDrop UltraC", "NanoDrop Ultra FL", "NanoDrop UltraC FL",
    "NanoDrop One", "NanoDrop OneC", "NanoDrop Eight", "NanoDrop Lite Plus",
    "NanoDrop 2000", "NanoDrop 2000c",
)


def _model_name(value):
    name = value.strip().casefold().removeprefix("nanodrop ").replace(" ", "")
    for model in MODELS:
        if model.removeprefix("NanoDrop ").casefold().replace(" ", "") == name:
            return model
    raise ValueError(f"Unsupported NanoDrop model: {value!r}")


def read_csv(source):

    if isinstance(source, (str, Path)):
        content = Path(source).read_bytes()

    elif isinstance(source, bytes):
        content = source

    elif hasattr(source, "read"):
        content = source.read()

    else:
        raise TypeError("Unsupported file input")

    if isinstance(content, bytes):
        content = content.decode("utf-16")

    return list(
        csv.reader(
            io.StringIO(content),
            delimiter="\t"
        )
    )


def parse_metadata(rows):
    return {row[0].strip().rstrip(':'): row[1].strip()
            for row in rows if len(row) >= 2 and row[0].strip()}


def _numeric(value):
    if not value.strip():
        return None
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f'Non-finite value: {value}')
    return result


def _parse_measured_at(value):
    formats = (
        '%m/%d/%Y %H:%M',
        '%m/%d/%Y %H:%M:%S',
        '%m/%d/%Y %I:%M %p',
        '%m/%d/%Y %I:%M:%S %p',
    )
    for date_format in formats:
        try:
            return datetime.strptime(value, date_format).isoformat()
        except ValueError:
            continue
    raise ValueError(f'Unsupported measurement date: {value!r}')


def parse_nucleic_acid(header, rows):
    fields = {'ng/µL': 'concentration_ng_ul', 'A260/A280': 'a260_a280',
              'A260/A230': 'a260_a230', 'A260': 'a260', 'A280': 'a280'}
    header = [v.strip().replace('μ', 'µ') for v in header]
    if len(set(header)) != len(header):
        raise ValueError('Duplicate column names')
    required = ['#', 'Date', 'Sample Name', *fields]
    missing = set(required) - set(header)
    if missing:
        raise ValueError(f'Missing columns: {sorted(missing)}')
    idx = {name: header.index(name) for name in required}
    spectral = []
    for i, name in enumerate(header):
        try:
            wavelength = float(name)
        except ValueError:
            continue
        if not math.isfinite(wavelength) or wavelength <= 0:
            raise ValueError(f'Invalid wavelength: {name}')
        spectral.append((i, wavelength))
    spectral.sort(key=lambda x: x[1])
    wavelengths = [w for _, w in spectral]
    if not wavelengths or len(set(wavelengths)) != len(wavelengths):
        raise ValueError('Missing or duplicate wavelengths')
    known = set(idx.values()) | {i for i, _ in spectral}
    measurements = []
    for row in rows:
        if not any(v.strip() for v in row):
            continue
        if len(row) != len(header):
            raise ValueError(f'Unexpected column count: {row[:3]}')
        m = {'measurement_index': int(row[idx['#']]),
             'measured_at': _parse_measured_at(row[idx['Date']]),
             'sample_name': row[idx['Sample Name']]}
        m.update({key: _numeric(row[idx[name]]) for name, key in fields.items()})
        m['spectrum_absorbance'] = [_numeric(row[i]) for i, _ in spectral]
        extra = {name: row[i] for i, name in enumerate(header) if i not in known}
        if extra:
            m['extra_fields'] = extra
        measurements.append(m)
    return {'wavelength_nm': wavelengths, 'measurement_count': len(measurements),
            'measurements': measurements}


def parse_rna(header, rows):
    return parse_nucleic_acid(header, rows)


def parse_dsdna(header, rows):
    return parse_nucleic_acid(header, rows)


def parse_ssdna(header, rows):
    return parse_nucleic_acid(header, rows)


APPLICATIONS = {
    "dsDNA": parse_dsdna,
    "ssDNA": parse_ssdna,
    "RNA": parse_rna,
}


def read_export(path):
    if path.suffix.casefold() != ".csv":
        raise ValueError("Only NanoDrop CSV exports are supported")
    rows = read_csv(path)
    header_idx = next((i for i, row in enumerate(rows)
                       if [v.strip() for v in row[:3]] == ['#', 'Date', 'Sample Name']), None)
    if header_idx is None:
        raise ValueError('NanoDrop measurement header not found')
    metadata = parse_metadata(rows[:header_idx])
    return metadata, rows[header_idx], rows[header_idx+1:]


def parse_csv(file_path, *, model=None, export=None):
    path = Path(file_path)
    metadata, header, measurements = export or read_export(path)
    serial = metadata.get("Serial Number", "")
    instrument = SERIAL_PREFIXES.get(serial[:3].upper())
    if model is not None:
        requested = _model_name(model)
        if instrument and requested != instrument:
            raise ValueError(f"Conflicting models: serial indicates {instrument}, got {requested}")
        instrument = requested
    for key in ("Instrument Model", "Model", "Instrument Type"):
        if metadata.get(key):
            exported = _model_name(metadata[key])
            if instrument and instrument != exported:
                raise ValueError(f"Conflicting models: {instrument} and {exported}")
            instrument = exported

    raw = metadata.get("Application", "").casefold()
    application = next((app for app in APPLICATIONS if app.casefold() == raw), None)
    if not application:
        raise ValueError(f"Unsupported application: {raw!r}")
    data = APPLICATIONS[application](header, measurements)
    return {'schema_version': '1.0', 'instrument': instrument or 'NanoDrop (unknown model)',
            'application': application,
            'source_file': path.name, 'metadata': metadata, **data}


def csv_to_json(file_path, output_path=None, *, model=None):

    source = Path(file_path)

    if output_path is None:
        output = source.parent.parent / "parsed" / f"{source.stem}.json"
    else:
        output = Path(output_path)

    output.parent.mkdir(parents=True, exist_ok=True)

    if source.resolve() == output.resolve():
        raise ValueError("Output must differ from input")

    data = parse_csv(source, model=model)

    output.write_text(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=2,
            allow_nan=False
        ),
        encoding="utf-8"
    )

    return output
