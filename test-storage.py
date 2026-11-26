import os
import tempfile
import unittest

from storage import load_records, save_records


def sample():
    return [
        {"id": 1, "title": "Математика", "category": "учёба", "amount": 4, "completed": False},
        {"id": 2, "title": "Физика", "category": "учёба", "amount": 2, "completed": True},
    ]


class TestStorage(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "data.json")
            ok, _ = save_records(path, sample())
            self.assertTrue(ok)
            loaded, error = load_records(path)
            self.assertIsNone(error)
            self.assertEqual(loaded, sample())

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "nope.json")
            records, error = load_records(path)
            self.assertEqual(records, [])
            self.assertEqual(error, "файл не найден")

    def test_broken_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "data.json")
            with open(path, "w", encoding="utf-8") as f:
                f.write("{broken")
            records, error = load_records(path)
            self.assertIsNone(records)
            self.assertIn("JSON", error)

    def test_duplicate_ids_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "data.json")
            records = sample()
            records[1]["id"] = 1
            ok, _ = save_records(path, records)
            self.assertFalse(ok)

    def test_bad_structure(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "data.json")
            with open(path, "w", encoding="utf-8") as f:
                f.write('{"not": "list"}')
            records, error = load_records(path)
            self.assertIsNone(records)
            self.assertIn("списк", error)


if __name__ == "__main__":
    unittest.main()