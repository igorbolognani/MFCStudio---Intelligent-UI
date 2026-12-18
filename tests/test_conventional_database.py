from pathlib import Path
import runpy
import sqlite3
import unittest

EXPORT = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/export-conventional-database.py"))
INDEX = EXPORT["INDEX"]


class DatabaseTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = sqlite3.connect(":memory:")
        EXPORT["build"](cls.db)

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def test_no_article_family_leaks_to_another_arm(self):
        for family, families in self.db.execute("SELECT arm_family, families FROM measured_arms"):
            if family is not None:
                self.assertIn(family, families.split())
                self.assertEqual(len(family), 2)
        self.assertEqual(self.db.execute("SELECT arm_family FROM measured_arms WHERE id='O005'").fetchone(), (None,))
        self.assertEqual(self.db.execute("SELECT arm_family FROM measured_arms WHERE id='CATOBS004'").fetchone(), ("F1",))
        self.assertFalse(self.db.execute("SELECT 1 FROM comparison_review WHERE status!='context_only' OR "
                                         "arm_family IS NULL OR review_flags!='context_only'").fetchone())

    def test_conversion_range_and_uncertain_units(self):
        obs = dict(id="test", status="context_only", unit="uW/cm2", value="100",
                   spread_or_upper="150", statistic="reported_range", locator="Table 1")
        result = INDEX["normalized"](obs)
        self.assertEqual(result["normalized_unit"], "W/m2")
        self.assertEqual(float(result["normalized_value"]), 1.0)
        self.assertEqual(float(result["normalized_spread_or_upper"]), 1.5)
        for override in (dict(value="NaN"), dict(spread_or_upper="99"), dict(unit="mW m²"), dict(locator="NR")):
            with self.assertRaises(ValueError):
                INDEX["normalized"]({**obs, **override})
        self.assertEqual(INDEX["normalized"](dict(obs, unit="mW m²", status="quality_hold"))["normalized_unit"], "NR")
        self.assertEqual(self.db.execute("SELECT normalized_value FROM observations WHERE id='CATOBS005'").fetchone(),
                         (0.84,))

    def test_independent_recalculation_and_provenance(self):
        self.assertEqual(self.db.execute("SELECT reference,calculated FROM consistency_checks WHERE "
                                         "system='CB' AND formula='I² × 10 Ω'").fetchone(), (480, 0.49))
        self.assertFalse(self.db.execute("SELECT * FROM first_actions GROUP BY key HAVING count(*)>1").fetchone())
        self.assertFalse(self.db.execute("SELECT * FROM worklist w JOIN publications p ON w.key=p.key "
                                         "WHERE p.editorial IS NOT NULL").fetchone())
        self.assertFalse(self.db.execute("SELECT * FROM curve_data WHERE series_id='series-L096' AND "
                                         "status!='quarantined_for_modeling'").fetchone())

    def test_rendered_header_has_both_identifiers_and_complete_body(self):
        check = EXPORT["A"]["rendered_identity"]
        row = dict(title="Current from a test cell", doi="10.1234/abc")
        example = ('Current from a test cell\nDOI: 10.1234/abc\n' + 'body ' * 900 + '\n## References')
        self.assertEqual(check(example.encode(), row), "doi_and_title:10.1234/abc")
        for raw in [example.replace('abc', 'abcd'), example.replace('Current', 'Energy'),
                    example.replace('## References', 'outage'), example.replace('10.1234/abc', '') + '\n10.1234/abc',
                    example + '\nChecking your browser']:
            with self.assertRaises(ValueError):
                check(raw.encode(), row)


if __name__ == "__main__":
    unittest.main()
