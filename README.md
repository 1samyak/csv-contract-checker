# CSV Contract Checker

A small, dependency-free Python utility for validating tabular data before analysis or model training.

It checks headers, required values, integer and finite-number fields, ISO calendar dates, unique keys, and malformed rows. Validation errors include line numbers without printing the original values.

## Quick start

Requires Python 3.10+.

```sh
python csv_contract.py example.csv contract.json
python -m unittest -v
```

The included data is synthetic. A valid file produces `"valid": true` and exits with code 0; contract violations return code 1; unreadable inputs or invalid contract syntax return code 2.

## Contract format

```json
{
  "columns": {
    "id": {"type": "integer", "unique": true},
    "value": {"type": "number"},
    "date": {"type": "date"},
    "note": {"required": false}
  },
  "allow_extra_columns": false
}
```

Supported types: `string`, `integer`, `number`, `date`. A field is required unless explicitly set to false. Uniqueness is evaluated after conversion; missing optional values are ignored. Records are streamed; uniqueness tracking and error collection require memory proportional to their sizes.

## Scope

No database, external service, or financial data is required. This is a data-quality check, not a guarantee of semantic correctness.

Contributions and bug reports are welcome. See the MIT license.
