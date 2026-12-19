# JSON and CSV Toolkit

[![CI](https://github.com/arghhub666/json-and-csv-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/arghhub666/json-and-csv-toolkit/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE) [![Agensi](https://img.shields.io/badge/Agensi-free_skill-7c3aed)](https://agensi.io/skills/json-and-csv-toolkit)

A free AI-agent skill for the small data problems that stop work: a
trailing comma in JSON, a comma inside a name that splits a CSV row,
a nested address that will not fit in a spreadsheet.

**Get the skill:** https://agensi.io/skills/json-and-csv-toolkit

## What it does

- Validates JSON and points at the exact line and column where it
  breaks, with a marker under the spot
- Pretty-prints JSON, with optional key sorting
- Converts JSON to CSV, flattening nested objects into dotted
  columns like `address.street`
- Converts CSV to JSON, values as text by default, real numbers and
  booleans when you ask for types
- Flattens nested JSON into dotted and indexed keys
- Reports each CSV column as integer, number, boolean, text, mixed,
  or empty, with empty-cell counts

Quoted commas, doubled quotes, unicode, spreadsheet byte order
marks, and comma, semicolon, tab, or pipe delimiters are handled by
a parser, not by splitting lines on commas.

## Honest limits

JSON to CSV needs an array of objects; plain lists are refused with
a clear message. Type conversion is per value and can turn a code
like `007` into `7`, which is why it is off by default. The skill
converts and reports; it does not clean duplicates or invent
missing values.

## Requirements

An AI agent that can run Python 3. The included script uses only the
standard library. No account, API key, or network access needed.

Free on Agensi: https://agensi.io/skills/json-and-csv-toolkit

## What's inside

This repository contains the complete free skill package:

- `SKILL.md`
- `scripts/toolkit.py`
- `references/formats.md`
- `LICENSE` - MIT License
- `.github/workflows/ci.yml` - automated checks that run on every push

The same skill is also listed for free on Agensi: https://agensi.io/skills/json-and-csv-toolkit

## License

[MIT](LICENSE). Copyright (c) 2026 ARGH.
