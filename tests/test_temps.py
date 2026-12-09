"""Échelles de temps : jour julien et écart TT − UTC (secondes intercalaires)."""
from trajectoires.orbite import jd_cal, tt_moins_utc


def test_j2000():
    assert jd_cal(2000, 1, 1.5) == 2451545.0


def test_tt_moins_utc_avant_2006():
    # Apophis est découvert en 2004 : TAI − UTC = 32 s depuis 1999
    assert tt_moins_utc(jd_cal(2004, 12, 20)) == 64.184


def test_tt_moins_utc_depuis_2017():
    assert tt_moins_utc(jd_cal(2021, 1, 1)) == 69.184
