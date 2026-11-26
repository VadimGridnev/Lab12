import unittest

from logic import (
    add_record,
    delete_record,
    find_records,
    next_id,
    set_completed,
    statistics,
    validate_records,
)


def sample():
    return [
        {"id": 1, "title": "Математика", "category": "учёба", "amount": 4, "completed": False},
        {"id": 2, "title": "Физика", "category": "учёба", "amount": 2, "completed": True},
    ]


class TestValidate(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate_records(sample()), (True, None))

    def test_empty_list(self):
        self.assertEqual(validate_records([]), (True, None))

    def test_not_list(self):
        ok, _ = validate_records({})
        self.assertFalse(ok)

    def test_duplicate_id(self):
        records = sample()
        records[1]["id"] = 1
        ok, error = validate_records(records)
        self.assertFalse(ok)
        self.assertIn("повторяющийся", error)

    def test_bool_amount_rejected(self):
        records = sample()
        records[0]["amount"] = True
        ok, _ = validate_records(records)
        self.assertFalse(ok)

    def test_completed_must_be_bool(self):
        records = sample()
        records[0]["completed"] = 1
        ok, _ = validate_records(records)
        self.assertFalse(ok)

    def test_missing_key(self):
        records = sample()
        del records[0]["category"]
        ok, _ = validate_records(records)
        self.assertFalse(ok)


class TestOperations(unittest.TestCase):
    def test_next_id_empty(self):
        self.assertEqual(next_id([]), 1)

    def test_next_id_after_delete(self):
        records = sample()
        delete_record(records, 1)
        self.assertEqual(next_id(records), 3)

    def test_add_record_strips_and_false(self):
        records = []
        record = add_record(records, "  Python  ", " учёба ", 5)
        self.assertEqual(record["title"], "Python")
        self.assertEqual(record["category"], "учёба")
        self.assertIs(record["completed"], False)
        self.assertEqual(record["id"], 1)

    def test_duplicate_titles_allowed(self):
        records = []
        add_record(records, "Python", "учёба", 2)
        add_record(records, "Python", "учёба", 3)
        self.assertEqual(len(records), 2)
        self.assertNotEqual(records[0]["id"], records[1]["id"])

    def test_find_case_insensitive(self):
        records = sample()
        self.assertEqual(len(find_records(records, "физ")), 1)
        self.assertEqual(find_records(records, "PY"), [])

    def test_find_empty_rejected(self):
        with self.assertRaises(ValueError):
            find_records(sample(), "   ")

    def test_set_completed_unknown(self):
        records = sample()
        self.assertFalse(set_completed(records, 99, True))
        self.assertFalse(records[0]["completed"])

    def test_delete_unknown(self):
        records = sample()
        self.assertFalse(delete_record(records, 99))
        self.assertEqual(len(records), 2)

    def test_statistics(self):
        records = sample()
        records.append(
            {"id": 3, "title": "Химия", "category": "наука", "amount": 1, "completed": False}
        )
        stats = statistics(records)
        self.assertEqual(stats["total"], 3)
        self.assertEqual(stats["completed"], 1)
        self.assertEqual(stats["not_completed"], 2)
        self.assertEqual(stats["total_amount"], 7)
        self.assertEqual(list(stats["by_category"].keys()), ["наука", "учёба"])
        self.assertEqual(stats["by_category"]["учёба"], 6)

    def test_statistics_empty(self):
        stats = statistics([])
        self.assertEqual(stats["total"], 0)
        self.assertEqual(stats["total_amount"], 0)
        self.assertEqual(stats["by_category"], {})


if __name__ == "__main__":
    unittest.main()
