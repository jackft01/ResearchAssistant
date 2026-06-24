import unittest
from pathlib import Path

from investment_intel.db.connection import connect, init_database
from investment_intel.ingest.fixtures import load_fixture_dir


class DatabaseTest(unittest.TestCase):
    def test_database_initializes_and_loads_fixtures(self):
        import tempfile

        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "test.sqlite3"
            init_database(db_path)

            with connect(db_path) as conn:
                counts = load_fixture_dir(conn, Path("fixtures/sample"))
                self.assertEqual(counts["companies"], 2)
                self.assertEqual(counts["events"], 2)
                row = conn.execute("SELECT COUNT(*) AS count FROM raw_documents").fetchone()
                self.assertEqual(row["count"], 2)


if __name__ == "__main__":
    unittest.main()
