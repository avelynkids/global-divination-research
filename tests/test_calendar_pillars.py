import unittest
from datetime import datetime, timedelta, timezone
from engine.calendar_pillars import month_pillar_for_year_stem_and_branch, sexagenary_year_pillar, year_month_pillars_at
from engine.solar_terms import SolarTermEvent
UTC = timezone.utc

class CalendarPillarTests(unittest.TestCase):
    def test_sexagenary_year_cycle_anchor(self):
        self.assertEqual(sexagenary_year_pillar(1984), "甲子")
        self.assertEqual(sexagenary_year_pillar(2024), "甲辰")
        self.assertEqual(sexagenary_year_pillar(2026), "丙午")
    def test_five_tiger_month_stem_rules(self):
        expected = {"甲":"丙寅","己":"丙寅","乙":"戊寅","庚":"戊寅","丙":"庚寅","辛":"庚寅","丁":"壬寅","壬":"壬寅","戊":"甲寅","癸":"甲寅"}
        for stem, pillar in expected.items():
            self.assertEqual(month_pillar_for_year_stem_and_branch(stem, "寅"), pillar)
    def test_hko_2026_lichun_instant_boundary(self):
        lichun = datetime(2026, 2, 3, 20, 2, tzinfo=UTC)  # HKO publishes 4 Feb 04:02 HKT to the minute; this is a synthetic boundary fixture, not a second-precision claim.
        events = [
            SolarTermEvent("立春",315,"jie","寅",lichun),
            SolarTermEvent("立春",315,"jie","寅",datetime(2025,2,3,14,0,tzinfo=UTC)),
            SolarTermEvent("小寒",285,"jie","丑",datetime(2026,1,5,3,0,tzinfo=UTC)),
            SolarTermEvent("大雪",255,"jie","子",datetime(2025,12,7,9,0,tzinfo=UTC)),
            SolarTermEvent("驚蟄",345,"jie","卯",datetime(2026,3,5,2,0,tzinfo=UTC)),
        ]
        before = year_month_pillars_at(lichun - timedelta(seconds=1), events)
        at = year_month_pillars_at(lichun, events)
        self.assertEqual((before.year_pillar,before.month_pillar),("乙巳","己丑"))
        self.assertEqual((at.year_pillar,at.month_pillar),("丙午","庚寅"))
    def test_term_instant_is_inclusive(self):
        instant = datetime(2026,2,3,20,2,tzinfo=UTC)
        events = [SolarTermEvent("立春",315,"jie","寅",instant),SolarTermEvent("小寒",285,"jie","丑",datetime(2026,1,5,3,0,tzinfo=UTC)),SolarTermEvent("大雪",255,"jie","子",datetime(2025,12,7,9,0,tzinfo=UTC))]
        self.assertEqual(year_month_pillars_at(instant, events).year_pillar,"丙午")

    def test_2025_january_requires_2024_lichun_and_daxue_prehistory(self):
        events = [
            SolarTermEvent("立春",315,"jie","寅",datetime(2024,2,4,8,27,tzinfo=UTC)),
            SolarTermEvent("大雪",255,"jie","子",datetime(2024,12,6,15,17,tzinfo=UTC)),
            SolarTermEvent("小寒",285,"jie","丑",datetime(2025,1,5,2,33,tzinfo=UTC)),
            SolarTermEvent("立春",315,"jie","寅",datetime(2025,2,3,14,10,tzinfo=UTC)),
        ]
        jan_first = year_month_pillars_at(datetime(2025,1,1,tzinfo=UTC), events)
        self.assertEqual((jan_first.year_pillar,jan_first.month_pillar),("甲辰","丙子"))
        at_xiaohan = year_month_pillars_at(datetime(2025,1,5,2,33,tzinfo=UTC), events)
        self.assertEqual((at_xiaohan.year_pillar,at_xiaohan.month_pillar),("甲辰","丁丑"))
        at_lichun = year_month_pillars_at(datetime(2025,2,3,14,10,tzinfo=UTC), events)
        self.assertEqual((at_lichun.year_pillar,at_lichun.month_pillar),("乙巳","戊寅"))

    # Synthetic instants test event-history selection, not historical ephemeris accuracy.
    def test_1970_january_requires_1969_lichun_and_daxue_prehistory(self):
        events = [
            SolarTermEvent("立春",315,"jie","寅",datetime(1969,2,4,0,0,tzinfo=UTC)),
            SolarTermEvent("大雪",255,"jie","子",datetime(1969,12,7,0,0,tzinfo=UTC)),
            SolarTermEvent("小寒",285,"jie","丑",datetime(1970,1,5,0,0,tzinfo=UTC)),
            SolarTermEvent("立春",315,"jie","寅",datetime(1970,2,4,0,0,tzinfo=UTC)),
        ]
        jan_first = year_month_pillars_at(datetime(1970,1,1,tzinfo=UTC), events)
        self.assertEqual((jan_first.year_pillar,jan_first.month_pillar),("己酉","丙子"))
        at_xiaohan = year_month_pillars_at(datetime(1970,1,5,0,0,tzinfo=UTC), events)
        self.assertEqual((at_xiaohan.year_pillar,at_xiaohan.month_pillar),("己酉","丁丑"))

    # Synthetic instants test event-history selection, not historical ephemeris accuracy.
    def test_2013_january_requires_2012_lichun_and_daxue_prehistory(self):
        events = [
            SolarTermEvent("立春",315,"jie","寅",datetime(2012,2,4,0,0,tzinfo=UTC)),
            SolarTermEvent("大雪",255,"jie","子",datetime(2012,12,7,0,0,tzinfo=UTC)),
            SolarTermEvent("小寒",285,"jie","丑",datetime(2013,1,5,0,0,tzinfo=UTC)),
            SolarTermEvent("立春",315,"jie","寅",datetime(2013,2,4,0,0,tzinfo=UTC)),
        ]
        jan_first = year_month_pillars_at(datetime(2013,1,1,tzinfo=UTC), events)
        self.assertEqual((jan_first.year_pillar,jan_first.month_pillar),("壬辰","壬子"))
        at_xiaohan = year_month_pillars_at(datetime(2013,1,5,0,0,tzinfo=UTC), events)
        self.assertEqual((at_xiaohan.year_pillar,at_xiaohan.month_pillar),("壬辰","癸丑"))

    def test_january_calculation_rejects_missing_previous_lichun(self):
        events = [
            SolarTermEvent("小寒",285,"jie","丑",datetime(2025,1,5,0,0,tzinfo=UTC)),
            SolarTermEvent("立春",315,"jie","寅",datetime(2025,2,3,0,0,tzinfo=UTC)),
        ]
        with self.assertRaisesRegex(ValueError,"preceding 立春"):
            year_month_pillars_at(datetime(2025,1,1,tzinfo=UTC), events)

if __name__ == "__main__":
    unittest.main()
