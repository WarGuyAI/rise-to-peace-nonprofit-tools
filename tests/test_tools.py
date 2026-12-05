import csv
import os
import tempfile
import unittest

from nonprofit_tools.dedupe import find_duplicates
from nonprofit_tools.normalize import clean_email, clean_name, clean_phone, name_key
from nonprofit_tools.validate import validate_csv, validate_rows

SAMPLE = os.path.join(os.path.dirname(__file__), "..", "examples", "people_sample.csv")


class NormalizeTests(unittest.TestCase):
    def test_clean_name_spaces_and_case(self):
        self.assertEqual(clean_name("  amina   RAHIMI "), "Amina Rahimi")

    def test_clean_name_hyphen(self):
        self.assertEqual(clean_name("mary-jane watson"), "Mary-Jane Watson")

    def test_clean_name_empty(self):
        self.assertEqual(clean_name(""), "")
        self.assertEqual(clean_name(None), "")

    def test_clean_email(self):
        self.assertEqual(clean_email(" A@B.ORG "), "a@b.org")

    def test_clean_phone(self):
        self.assertEqual(clean_phone("(202) 555-0101"), "12025550101")
        self.assertEqual(clean_phone("12025550101"), "12025550101")
        self.assertEqual(clean_phone("555-01"), "")

    def test_name_key_ignores_accents(self):
        self.assertEqual(name_key("José  Núñez"), "jose nunez")


class ValidateTests(unittest.TestCase):
    def test_missing_and_bad_email(self):
        rows = [{"name": "", "email": "x@y.org"}, {"name": "A", "email": "nope"}]
        issues = validate_rows(rows)
        self.assertEqual([(i.row, i.field) for i in issues], [(1, "name"), (2, "email")])

    def test_missing_column(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="") as fh:
            csv.writer(fh).writerow(["name"])
            path = fh.name
        try:
            issues = validate_csv(path)
            self.assertEqual(len(issues), 1)
            self.assertEqual(issues[0].field, "email")
        finally:
            os.unlink(path)

    def test_sample_file_issues(self):
        issues = validate_csv(SAMPLE)
        # Sofia's email has no dot after the @, and one row has no name.
        self.assertEqual([(i.row, i.field) for i in issues], [(4, "email"), (5, "name")])


class DedupeTests(unittest.TestCase):
    def setUp(self):
        with open(SAMPLE, newline="", encoding="utf-8-sig") as fh:
            self.rows = list(csv.DictReader(fh))

    def test_sample_duplicates(self):
        found = find_duplicates(self.rows)
        by_rows = {d["rows"]: d for d in found}
        self.assertEqual(set(by_rows), {(1, 2), (3, 6)})
        self.assertEqual(by_rows[(1, 2)]["strength"], "strong")
        self.assertEqual(set(by_rows[(1, 2)]["reasons"]), {"same email", "same phone", "same name"})
        # Same name only: weak, needs a person to decide.
        self.assertEqual(by_rows[(3, 6)]["strength"], "weak")

    def test_no_duplicates(self):
        rows = [{"name": "A B", "email": "a@x.org"}, {"name": "C D", "email": "c@x.org"}]
        self.assertEqual(find_duplicates(rows), [])

    def test_blank_values_do_not_match(self):
        rows = [{"name": "", "email": "", "phone": ""}, {"name": "", "email": "", "phone": ""}]
        self.assertEqual(find_duplicates(rows), [])


if __name__ == "__main__":
    unittest.main()
