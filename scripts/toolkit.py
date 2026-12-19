#!/usr/bin/env python3
"""JSON and CSV toolkit. Python 3 standard library only.

Commands:
  validate FILE            Check JSON, point at the line and column of any error
  format FILE [--sort]     Pretty-print JSON with two-space indent
  json2csv FILE [--flatten]  Convert a JSON array of objects to CSV
  csv2json FILE [--types]  Convert CSV to a JSON array of objects
  flatten FILE             Flatten nested JSON objects into dotted keys
  columns FILE             Report the type of each CSV column

Use - as FILE to read from standard input.
Exit code is 0 on success, 1 on a data error, 2 on a usage error.
"""

import csv
import io
import json
import sys


def read_input(path):
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8-sig") as handle:
        return handle.read()


def parse_json(text):
    """Return (data, error_message). One of the two is None."""
    try:
        return json.loads(text), None
    except json.JSONDecodeError as err:
        lines = text.splitlines()
        pointer = ""
        if 1 <= err.lineno <= len(lines):
            pointer = "\n  " + lines[err.lineno - 1].strip()[:100]
            pointer += "\n  " + " " * min(err.colno - 1, 99) + "^"
        return None, (
            f"Invalid JSON: {err.msg} at line {err.lineno}, "
            f"column {err.colno}.{pointer}"
        )


def flatten_obj(obj, prefix="", out=None):
    if out is None:
        out = {}
    if isinstance(obj, dict):
        if not obj:
            out[prefix] = None
        for key, value in obj.items():
            name = f"{prefix}.{key}" if prefix else str(key)
            flatten_obj(value, name, out)
    elif isinstance(obj, list):
        if not obj:
            out[prefix] = None
        for index, value in enumerate(obj):
            flatten_obj(value, f"{prefix}.{index}", out)
    else:
        out[prefix] = obj
    return out


def cell(value):
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return value


def json_to_csv(data, flatten=False):
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list) or not data:
        raise ValueError("Expected a JSON array of objects, or one object.")
    rows = []
    for item in data:
        if not isinstance(item, dict):
            raise ValueError("Every item in the array must be an object.")
        rows.append(flatten_obj(item) if flatten else item)
    fields = []
    for row in rows:
        for key in row:
            if key not in fields:
                fields.append(key)
    # Drop columns that are empty in every row, which flattening an
    # empty list or object would otherwise leave behind.
    fields = [key for key in fields
              if any(cell(row.get(key)) != "" for row in rows)]
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({key: cell(row.get(key)) for key in fields})
    return buffer.getvalue()


def sniff_dialect(text):
    """Pick the delimiter whose rows agree with the header width.

    csv.Sniffer misreads files with doubled quotes inside quoted fields,
    so each candidate is tried for real and scored instead.
    """
    best = None
    for delimiter in (",", ";", "\t", "|"):
        try:
            rows = list(csv.reader(io.StringIO(text), delimiter=delimiter))
        except csv.Error:
            continue
        rows = [row for row in rows if row]
        if not rows or len(rows[0]) < 2:
            continue
        width = len(rows[0])
        matching = sum(1 for row in rows if len(row) == width)
        score = (matching, width)
        if best is None or score > best[0]:
            best = (score, delimiter)
    dialect = csv.excel
    if best is not None:
        class Detected(csv.excel):
            delimiter = best[1]
        dialect = Detected
    return dialect


def infer_value(raw):
    text = raw.strip()
    if text == "":
        return None
    lowered = text.lower()
    if lowered in ("true", "false"):
        return lowered == "true"
    try:
        return int(text)
    except ValueError:
        pass
    try:
        return float(text)
    except ValueError:
        return raw


def csv_rows(text):
    reader = csv.DictReader(io.StringIO(text), dialect=sniff_dialect(text))
    if reader.fieldnames is None:
        raise ValueError("The CSV has no header row.")
    rows = []
    for number, row in enumerate(reader, start=2):
        if None in row:
            raise ValueError(
                f"Row {number} has more fields than the header. "
                "Check for an unquoted comma."
            )
        rows.append(row)
    return reader.fieldnames, rows


def csv_to_json(text, types=False):
    _, rows = csv_rows(text)
    if types:
        rows = [{k: infer_value(v or "") for k, v in row.items()} for row in rows]
    return json.dumps(rows, ensure_ascii=False, indent=2) + "\n"


def column_type(values):
    seen = set()
    empty = 0
    for raw in values:
        value = (raw or "").strip()
        if value == "":
            empty += 1
            continue
        if value.lower() in ("true", "false"):
            seen.add("boolean")
            continue
        try:
            int(value)
            seen.add("integer")
            continue
        except ValueError:
            pass
        try:
            float(value)
            seen.add("number")
            continue
        except ValueError:
            seen.add("text")
    if not seen:
        kind = "empty"
    elif seen == {"integer"}:
        kind = "integer"
    elif seen <= {"integer", "number"}:
        kind = "number"
    elif len(seen) == 1:
        kind = next(iter(seen))
    else:
        kind = "mixed (" + ", ".join(sorted(seen)) + ")"
    return kind, empty


def columns_report(text):
    fields, rows = csv_rows(text)
    lines = [f"{len(rows)} data rows, {len(fields)} columns"]
    for field in fields:
        kind, empty = column_type([row.get(field) for row in rows])
        note = f", {empty} empty" if empty else ""
        lines.append(f"  {field}: {kind}{note}")
    return "\n".join(lines) + "\n"


def main(argv):
    if len(argv) < 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    command, path = argv[1], argv[2]
    flags = set(argv[3:])
    try:
        text = read_input(path)
    except OSError as err:
        print(f"Cannot read {path}: {err.strerror}", file=sys.stderr)
        return 1

    try:
        if command == "validate":
            data, error = parse_json(text)
            if error:
                print(error, file=sys.stderr)
                return 1
            kind = type(data).__name__
            size = len(data) if isinstance(data, (list, dict)) else 1
            print(f"Valid JSON. Top level: {kind}, {size} item(s).")
        elif command == "format":
            data, error = parse_json(text)
            if error:
                print(error, file=sys.stderr)
                return 1
            print(json.dumps(data, ensure_ascii=False, indent=2,
                             sort_keys="--sort" in flags))
        elif command == "json2csv":
            data, error = parse_json(text)
            if error:
                print(error, file=sys.stderr)
                return 1
            sys.stdout.write(json_to_csv(data, flatten="--flatten" in flags))
        elif command == "csv2json":
            sys.stdout.write(csv_to_json(text, types="--types" in flags))
        elif command == "flatten":
            data, error = parse_json(text)
            if error:
                print(error, file=sys.stderr)
                return 1
            if isinstance(data, list):
                flat = [flatten_obj(item) if isinstance(item, dict)
                        else {"value": item} for item in data]
            else:
                flat = flatten_obj(data)
            print(json.dumps(flat, ensure_ascii=False, indent=2))
        elif command == "columns":
            sys.stdout.write(columns_report(text))
        else:
            print(f"Unknown command: {command}", file=sys.stderr)
            print(__doc__.strip(), file=sys.stderr)
            return 2
    except ValueError as err:
        print(str(err), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
