# Conversion rules in detail

Reference for the JSON and CSV Toolkit skill. These are the exact
rules `scripts/toolkit.py` follows, so answers to the user can be
precise instead of approximate.

## JSON reading

- Parsed with Python's strict JSON parser. Trailing commas, single
  quotes, unquoted keys, and comments are errors, reported with
  line, column, the offending line, and a caret.
- Files are decoded as UTF-8. A leading byte order mark is accepted
  and stripped.
- Duplicate keys in one object keep the last value, which is what
  every standard JSON parser does. Mention this if a user suspects
  missing data.

## JSON to CSV

- Input must be an array of objects, or a single object (treated as
  a one-row table). An empty array and an array of non-objects are
  refused with a message, exit code 1.
- Columns are the union of keys across all objects, in the order
  keys first appear. A missing key is an empty cell.
- With `--flatten`, nested objects become dotted keys
  (`address.street`) and lists become indexed keys (`tags.0`).
  Columns that end up empty in every row are dropped, so an empty
  list does not leave a stray column.
- Without `--flatten`, nested objects and lists are written as
  compact JSON text inside the cell.
- Booleans become `true` and `false`. Null becomes an empty cell.
  Numbers are written as-is.
- Quoting is standard CSV: a field containing the delimiter, a
  double quote, or a newline is wrapped in double quotes, and inner
  double quotes are doubled.

## CSV reading

- The first row is the header. A file with no header row is refused.
- Delimiter detection tries comma, semicolon, tab, and pipe. Each
  candidate parses the file for real; the winner is the one whose
  rows most often match the header width, with wider headers
  breaking ties. Comma is tried first, so plain files stay comma.
- Quoted fields may contain the delimiter, doubled quotes, and
  literal newlines. All three are read correctly.
- A row with more fields than the header is an error naming the row
  number. Rows with fewer fields get empty values for the rest.
- Blank lines are ignored by the parser.

## CSV to JSON

- Default: every value stays text, empty cells stay empty strings.
  This is the safe mode for codes with leading zeros.
- With `--types`, each value is converted on its own: empty becomes
  null, `true`/`false` (any case) become booleans, whole numbers
  become integers, decimals become numbers, everything else stays
  text exactly as written. Side effects to warn about: `007`
  becomes `7`, `120.0` becomes `120`, and a zip code like `69001`
  becomes a number.
- Output is a JSON array of objects, two-space indent, unicode kept
  readable.

## Column report

`columns` prints the data row count, then one line per column:

- `integer`: every non-empty value is a whole number.
- `number`: values are numeric, at least one with a decimal point.
- `boolean`: every non-empty value is `true` or `false`.
- `text`: every non-empty value is non-numeric text.
- `mixed (integer, text)`: more than one kind present. Usually one
  bad row or a code column; worth naming before converting.
- `empty`: no values at all.
- Empty cells are counted and shown when there are any.

## Flatten

- Objects become dotted keys at any depth. Lists become indexed
  keys. An array of objects flattens each object. A top-level list
  of plain values wraps each value as `{"value": ...}` so nothing
  is dropped silently.
- Empty objects and empty lists become null under their key, so the
  key still shows that it existed.

## Exit codes

- 0: success.
- 1: data problem (invalid JSON, wrong shape, unreadable file, bad
  CSV row). The message says what and where.
- 2: usage problem (missing or unknown command). Usage text is
  printed.
