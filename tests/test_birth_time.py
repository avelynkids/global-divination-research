import unittest
from datetime import date, time, datetime, timezone
from engine.birth_time import local_birth_datetime_to_utc, timezone_database_version

class BirthTimezoneTests(unittest.TestCase):
    def test_tzdb_version_is_recorded(self):
        self.assertTrue(timezone_database_version())

    def test_taiwan_is_utc_plus_eight(self):
        self.assertEqual(local_birth_datetime_to_utc(date(2026,1,1),time(8,0),"Asia/Taipei"),datetime(2026,1,1,0,0,tzinfo=timezone.utc))
    def test_nonexistent_dst_time_is_rejected(self):
        with self.assertRaises(ValueError):
            local_birth_datetime_to_utc(date(2024,3,10),time(2,30),"America/New_York")
    def test_ambiguous_dst_time_requires_fold(self):
        with self.assertRaises(ValueError):
            local_birth_datetime_to_utc(date(2024,11,3),time(1,30),"America/New_York")
        early = local_birth_datetime_to_utc(date(2024,11,3),time(1,30),"America/New_York",fold=0)
        late = local_birth_datetime_to_utc(date(2024,11,3),time(1,30),"America/New_York",fold=1)
        self.assertNotEqual(early,late)

if __name__ == "__main__":
    unittest.main()
