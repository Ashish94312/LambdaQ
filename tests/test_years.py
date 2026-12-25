from datetime import date
from extractor.experience import extract_years

AS_OF = date(2026, 12, 25)


def test_overlapping_jobs_not_counted_twice():
    text = """Experience
Engineer, Acme, Jan 2020 - Dec 2021
Freelancer, Jul 2021 - Jun 2022
"""
    assert extract_years(text, AS_OF) == 2.5


def test_present_uses_as_of():
    text = """Experience
Engineer, Acme, Jan 2024 - Present
"""
    assert extract_years(text, AS_OF) == 3.0


def test_education_dates_not_counted():
    text = """Education
B.Tech, Aug 2016 - May 2020
Experience
Engineer, Acme, Jan 2021 - Dec 2021
"""
    assert extract_years(text, AS_OF) == 1.0


def test_only_education_gives_zero():
    text = """Education
B.Tech, Aug 2016 - May 2020
"""
    assert extract_years(text, AS_OF) == 0