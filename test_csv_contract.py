import tempfile
import unittest
from pathlib import Path
from csv_contract import validate


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.contract = {"columns": {
            "id": {"type": "integer", "unique": True},
            "value": {"type": "number"},
            "date": {"type": "date"},
            "note": {"required": False}
        }, "allow_extra_columns": False}

    def check(self, data):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / "data.csv"
            p.write_text(data, encoding="utf-8")
            return validate(p, self.contract)

    def test_valid(self):
        result = self.check("id,value,date,note\n1,2.5,2026-01-01,\n")
        self.assertTrue(result["valid"])
        self.assertEqual(result["rows_checked"], 1)

    def test_invalid_numeric_and_date(self):
        result = self.check("id,value,date,note\n1,NaN,2026-02-30,x\n")
        self.assertEqual(len(result["errors"]), 2)

    def test_normalized_duplicates(self):
        result = self.check("id,value,date,note\n01,2,2026-01-01,\n1,3,2026-01-02,\n")
        self.assertIn("duplicate", result["errors"][0]["message"])

    def test_invalid_contract(self):
        with self.assertRaises(ValueError):
            validate("not opened.csv", [])
        with self.assertRaises(ValueError):
            validate("not opened.csv", {"columns": {"id": {"required": "no"}}})

    def test_missing_header(self):
        self.assertFalse(self.check("id,value\n1,2\n")["valid"])

    def test_short_row(self):
        self.assertFalse(self.check("id,value,date,note\n1,2\n")["valid"])

    def test_duplicate_header(self):
        self.assertFalse(self.check("id,id,value,date,note\n1,2,3,2026-01-01,\n")["valid"])

    def test_extra_column(self):
        self.assertFalse(self.check("id,value,date,note,x\n1,2,2026-01-01,,,\n")["valid"])


if __name__ == "__main__":
    unittest.main()
