#  parser.py
#
"""NanoDrop Ultra exported CSV parser. Importing this module has no side effects."""
#
# python nanodrop_parser.py "nanodrop.csv"
# python nanodrop_parser.py "nanodrop.csv" -o result.json
#
# NanoDrop Ultra
# formatting: CSV (recommended), NDU
# Metadata: 장비 시리얼번호, 사용자, application
# Measurement: Sample Name, 측정일시, 농도, 순도, 흡광도
# Spectrum: abosorbance by wavelength
#
#
# DEFS
# read_csv()
# parse_metadata()
# parse_dsdna()
# parse_ssdna()
# parse_rna()
# parse_na()
# parse_csv()
# csv_to_json()

import csv
import json
import math
from pathlib import Path
from datetime import datetime


import csv
import io
from pathlib import Path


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


def parse_rna(header, rows):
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
             'measured_at': datetime.strptime(row[idx['Date']], '%m/%d/%Y %H:%M').isoformat(),
             'sample_name': row[idx['Sample Name']]}
        m.update({key: _numeric(row[idx[name]]) for name, key in fields.items()})
        m['spectrum_absorbance'] = [_numeric(row[i]) for i, _ in spectral]
        extra = {name: row[i] for i, name in enumerate(header) if i not in known}
        if extra:
            m['extra_fields'] = extra
        measurements.append(m)
    return {'wavelength_nm': wavelengths, 'measurement_count': len(measurements),
            'measurements': measurements}


def parse_dsdna(header, rows):
    return parse_nucleic_acid(header, rows)


def parse_ssdna(header, rows):
    return parse_nucleic_acid(header, rows)


def parse_csv(file_path):
    path = Path(file_path)
    rows = read_csv(path)
    header_idx = next((i for i, row in enumerate(rows)
                       if [v.strip() for v in row[:3]] == ['#', 'Date', 'Sample Name']), None)
    if header_idx is None:
        raise ValueError('NanoDrop measurement header not found')
    metadata = parse_metadata(rows[:header_idx])
    application = metadata.get('Application', '').strip().casefold()
    parsers = {'dsdna': parse_dsdna, 'ssdna': parse_ssdna, 'rna': parse_rna}
    if application not in parsers:
        raise ValueError(f'Unsupported application: {application!r}')
    data = parsers[application](rows[header_idx], rows[header_idx+1:])
    return {'schema_version': '1.0', 'instrument': 'NanoDrop Ultra',
            'application': {'dsdna': 'dsDNA', 'ssdna': 'ssDNA', 'rna': 'RNA'}[application],
            'source_file': path.name, 'metadata': metadata, **data}


def csv_to_json(file_path, output_path=None):

    source = Path(file_path)

    if output_path is None:
        output = source.parent.parent / "parsed" / f"{source.stem}.json"
    else:
        output = Path(output_path)

    output.parent.mkdir(parents=True, exist_ok=True)

    if source.resolve() == output.resolve():
        raise ValueError("Output must differ from input")

    data = parse_csv(source)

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
