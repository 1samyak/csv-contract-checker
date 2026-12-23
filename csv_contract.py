"""Validate CSV data using a small, explicit JSON contract (standard library only)."""
import argparse
import csv
import json
import math
from datetime import date
from pathlib import Path


def validate(path, contract):
    if not isinstance(contract, dict):
        raise ValueError("contract must be a JSON object")
    if not isinstance(contract.get("allow_extra_columns", True), bool):
        raise ValueError("allow_extra_columns must be true or false")
    columns = contract.get("columns")
    if not isinstance(columns, dict) or not columns:
        raise ValueError("contract.columns must be a nonempty object")
    types = {"string", "integer", "number", "date"}
    for name, spec in columns.items():
        if not isinstance(spec, dict) or spec.get("type", "string") not in types:
            raise ValueError(f"invalid specification for {name}")
        for flag in ("required", "unique"):
            if flag in spec and not isinstance(spec[flag], bool):
                raise ValueError(f"{name}.{flag} must be true or false")
    errors = []
    seen = {name: set() for name, spec in columns.items() if spec.get("unique")}
    rows = 0
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames or []
        missing = [name for name in columns if name not in fields]
        if len(fields) != len(set(fields)):
            errors.append({"line": 1, "message": "duplicate header"})
        for name in missing:
            errors.append({"line": 1, "message": f"missing column: {name}"})
        if not contract.get("allow_extra_columns", True):
            for name in fields:
                if name not in columns:
                    errors.append({"line": 1, "message": f"unexpected column: {name}"})
        if errors:
            return {"rows_checked": 0, "errors": errors, "valid": False}
        for row in reader:
            rows += 1
            line = reader.line_num
            if None in row or any(value is None for value in row.values()):
                errors.append({"line": line, "message": "row width differs from header"})
                continue
            for name, spec in columns.items():
                raw = row[name].strip()
                if not raw:
                    if spec.get("required", True):
                        errors.append({"line": line, "message": f"{name}: required"})
                    continue
                kind = spec.get("type", "string")
                try:
                    if kind == "integer":
                        value = int(raw)
                    elif kind == "number":
                        value = float(raw)
                        if not math.isfinite(value):
                            raise ValueError
                    elif kind == "date":
                        value = date.fromisoformat(raw)
                        if value.isoformat() != raw:
                            raise ValueError
                    else:
                        value = raw
                except (ValueError, OverflowError):
                    errors.append({"line": line, "message": f"{name}: invalid {kind}"})
                    continue
                if name in seen:
                    if value in seen[name]:
                        errors.append({"line": line, "message": f"{name}: duplicate"})
                    seen[name].add(value)
    return {"rows_checked": rows, "errors": errors, "valid": not errors}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv")
    p.add_argument("contract")
    args = p.parse_args()
    try:
        result = validate(args.csv, json.loads(Path(args.contract).read_text(encoding="utf-8")))
    except (OSError, ValueError, csv.Error) as exc:
        p.exit(2, f"Input error: {exc}\n")
    print(json.dumps(result, indent=2))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
