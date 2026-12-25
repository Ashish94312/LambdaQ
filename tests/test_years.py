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

def test_numeric_month_dates():
    text = """Experience Details
1) Android Developer, Pixelmint Apps, 04/2023 - 11/2026
2) Android Trainee, Pixelmint Apps, 10/2022 - 03/2023
"""
    assert extract_years(text, AS_OF) == 4.2


def test_short_year_with_apostrophe():
    text = """Work Experience
Cloud Engineer, Skylark Networks, Jan'23 - Present
Support Engineer, Skylark Networks, Jul'20 - Dec'22
"""
    assert extract_years(text, AS_OF) == 6.5


def test_till_date_and_abbreviated_months():
    assert extract_years("EXPERIENCE\nEngineer, Jun 2018 - Till Date\n", AS_OF) == 8.6
    assert extract_years("WORK HISTORY\nSept. 2021 – Present\nJan. 2021 – Aug. 2021\n", AS_OF) == 6.0


def test_month_names_with_to():
    text = """EMPLOYMENT HISTORY
March 2021 to October 2024
August 2019 to February 2021
"""
    assert extract_years(text, AS_OF) == 5.2


def test_year_only_ranges():
    text = """Experience
2021 - Present: Data Scientist
2018 - 2020: Statistician
"""
    assert extract_years(text, AS_OF) == 8.0


def test_career_break_not_counted():
    text = """Employment
QA Engineer, Mar 2024 - Present
Career break, Jul 2023 - Feb 2024
Test Engineer, Jan 2021 - Jun 2023
"""
    assert extract_years(text, AS_OF) == 5.3


def test_volunteer_and_projects_not_counted():
    text = """Experience
Developer, Feb 2021 - Aug 2023
Volunteer
Website lead, Jan 2019 - Dec 2020
Project Experience
Home lab, Jan 2022 - Dec 2022
"""
    assert extract_years(text, AS_OF) == 2.6


def test_where_i_have_worked_heading():
    text = """Where I have worked
Data Engineer, Oct 2022 - Present
Where I studied
B.Tech, 2017 - 2021
"""
    assert extract_years(text, AS_OF) == 4.2


def test_two_column_layout():
    text = """Thomas Berg                                Skills
thomas.berg@example.org                    Go
Oslo, Norway                               PostgreSQL
                                           Redis
Experience                                 gRPC
Backend Developer, Fjordline Data          Docker
May 2022 - Present
Wrote stream processing services in Go.    Languages
                                           Norwegian
Developer, Birk Software                   English
Aug 2019 - Apr 2022
REST APIs and PostgreSQL schemas.          Education
                                           BSc Informatics
                                           2016 - 2019
"""
    assert extract_years(text, AS_OF) == 7.4


def test_stated_years_used_only_without_dates():
    assert extract_years("Farhan Ali\nI have 4 years of experience building web front ends.\n", AS_OF) == 4.0
    text = """PROFILE
DevOps engineer with 9 years of experience.
WORK HISTORY
Jan 2021 - Dec 2021
"""
    assert extract_years(text, AS_OF) == 1.0
