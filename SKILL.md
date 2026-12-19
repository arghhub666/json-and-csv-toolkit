---
name: json-and-csv-toolkit
description: Validate and pretty-print JSON with the exact line and column of any error, convert JSON to CSV and CSV to JSON, flatten nested JSON into dotted keys, and report the type of each CSV column. Handles quoted commas, doubled quotes, unicode, semicolon and tab delimiters, and byte order marks. Use when a user pastes or uploads JSON or CSV data and wants it checked, cleaned up, or converted.
---

# JSON and CSV Toolkit

Data breaks in predictable places: a trailing comma in JSON, a comma
inside a name that splits a CSV row in two, an address nested three
levels deep that a spreadsheet cannot read. This skill fixes those
with a small Python script, so the answer comes from a parser, not
from eyeballing the text.

The script is `scripts/toolkit.py`. It needs Python 3 and nothing
else. Every command takes a file path, or `-` to read standard input,
which is how pasted data gets in.

## When to use it

- A JSON file or API response will not parse and the user wants to
  know where it breaks.
- JSON needs to become a spreadsheet-ready CSV, or a CSV export
  needs to become JSON for an app or an API.
- Nested JSON needs flattening into dotted keys like
  `address.street` before it can be tabulated.
- A CSV of unknown origin needs a quick report: how many rows, what
  type each column holds, where the empty cells are.

Do not use it to invent data, fill in missing values, or guess what a
column means. It reports what is there.

## Commands

```
python3 scripts/toolkit.py validate data.json
python3 scripts/toolkit.py format data.json --sort
python3 scripts/toolkit.py json2csv data.json --flatten
python3 scripts/toolkit.py csv2json export.csv --types
python3 scripts/toolkit.py flatten data.json
python3 scripts/toolkit.py columns export.csv
```

Exit code 0 means success, 1 means a data problem, 2 means the
command itself was wrong. Errors go to standard error with the line
and column, plus the offending line and a caret under the spot.

## Workflow

1. **Check before converting.** Run `validate` on JSON first. If it
   fails, show the user the line, the column, and the caret line.
   Fix only what is clearly a typo, like a trailing comma or a
   missing quote, and say what you changed. Never silently rewrite
   data values.
2. **Pick the direction.** JSON to CSV needs an array of objects, or
   one object. If objects nest, add `--flatten` so `address.street`
   becomes its own column. Without `--flatten`, nested values are
   written as compact JSON inside the cell, which is rarely what a
   spreadsheet user wants.
3. **CSV to JSON, types off by default.** Plain `csv2json` keeps
   every value as text, which is the safe choice for codes, zip
   codes, and phone numbers. Add `--types` only when the user wants
   numbers and booleans as real JSON values. Warn them first: with
   `--types`, `007` becomes `7` and `120.0` becomes `120`.
4. **Report columns when the file is unfamiliar.** `columns` prints
   row count, then each column as integer, number, boolean, text,
   mixed, or empty, with the count of empty cells. A mixed column
   usually means one bad row; name it before converting.
5. **Show a preview, then the whole thing.** For large output, show
   the header and the first few rows, state the total row count, and
   save or attach the full result. Never paste thousands of rows
   into chat unasked.

## Worked example

Input `people.json`:

```json
[
  {"name": "Anaïs Lacroix", "age": 34, "city": "Lyon, France", "vip": true,
   "address": {"street": "12 Rue \"des Lilas\"", "zip": "69001"},
   "tags": ["beta", "early"]},
  {"name": "Kenji Sato", "age": 41, "city": "Kyoto", "vip": false,
   "address": {"street": "3 Sakura Lane", "zip": "600-8001"}, "tags": []}
]
```

`json2csv people.json --flatten` gives:

```csv
name,age,city,vip,address.street,address.zip,tags.0,tags.1
Anaïs Lacroix,34,"Lyon, France",true,"12 Rue ""des Lilas""",69001,beta,early
Kenji Sato,41,Kyoto,false,3 Sakura Lane,600-8001,,
```

Note what the parser handled: the comma in `Lyon, France` got
quoted, the quotes inside the street name got doubled, the accented
name stayed readable, and the empty `tags` list left blank cells
instead of breaking the row.

Broken input:

```json
{
  "items": [1, 2,],
}
```

`validate` answers: `Invalid JSON: Expecting value at line 2,
column 18`, with a caret under the trailing comma. Report that
exact spot to the user.

## Rules that keep the data honest

- Quoting follows the CSV standard: fields containing the delimiter,
  a quote, or a newline are wrapped in quotes, and inner quotes are
  doubled. Never split CSV lines on commas by hand.
- Unicode is preserved as readable text, not `\uXXXX` escapes.
  Files are read as UTF-8, and a byte order mark is stripped so the
  first column name stays clean.
- Delimiters are detected by trying comma, semicolon, tab, and pipe
  and scoring which one makes rows agree with the header width.
  European spreadsheet exports with semicolons work without flags.
- Missing keys become empty cells. Columns are the union of all keys,
  in first-seen order, so a key that appears only in row 50 still
  gets a column.
- A CSV row with more fields than the header is an error, reported
  with its row number. That is almost always an unquoted comma in
  the source. Do not guess where the split belongs; show the row.

## Limits, stated plainly

- JSON to CSV needs objects. An array of plain numbers or strings is
  refused with a clear message rather than turned into a one-column
  guess.
- Flattening turns lists into indexed keys (`tags.0`, `tags.1`).
  Long lists make wide tables. If a list holds whole records, that
  data probably wants its own table, and the skill should say so.
- Type inference with `--types` is per value, not per column. A
  column of mostly numbers with one `N/A` stays text for that cell.
- The script reads whole files into memory. It is built for everyday
  exports, not multi-gigabyte dumps.
- It converts and reports. It does not clean duplicates, fix
  spelling, or decide what empty cells should have been.

## Troubleshooting

- **"Expecting value" at a comma or bracket.** Usually a trailing
  comma, which JSON forbids. Remove it and re-validate.
- **"Expecting property name enclosed in double quotes".** Single
  quotes or unquoted keys, common in hand-written config. JSON
  requires double quotes.
- **Row has more fields than the header.** An unquoted comma inside
  a value, or the wrong delimiter. Check the named row in the
  source file.
- **First column name looks odd in the output.** The file likely
  starts with a byte order mark from a spreadsheet export. The
  script strips it; if it still looks wrong, ask for the file
  re-exported as UTF-8.
- **Numbers lost their leading zeros.** `--types` was used on codes.
  Re-run without it.
- **Everything lands in one column.** The delimiter is not comma,
  semicolon, tab, or pipe. Ask the user what separator the file
  uses before forcing a conversion.

See `references/formats.md` for the exact conversion rules and
`demo-run.md` for a recorded test run.
