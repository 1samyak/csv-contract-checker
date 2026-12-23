# CSV Contract Checker

If a column changes type or a supposedly unique key appears twice, catch it before the rest of your pipeline runs. This is a small CSV validator driven by a JSON contract.

```bash
python csv_contract.py example.csv contract.json
```

The included file produces:

```json
{
  "rows_checked": 2,
  "errors": [],
  "valid": true
}
```

## Write a contract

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

Columns accept `string`, `integer`, finite `number` and ISO `date` types. A field is required unless explicitly set to false; the column itself must still be present. Uniqueness is checked after conversion, so integer values "01" and "1" are duplicates. Empty optional fields don't participate in that check.

Reports include source line numbers and field names, not original values. Inconsistent row widths or duplicate headers are also flagged. By default additional columns are allowed; turn them off when the schema must match exactly.

Python 3.10+, standard library only. Rows are streamed, though unique values and error lists occupy memory. This validates structure and types, not business meaning. Exit 0 = valid; 1 = contract violation; 2 = unreadable input or invalid contract.

Tests: `python -m unittest -v`.

MIT license.
