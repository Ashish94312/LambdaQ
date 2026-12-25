from extractor.experience import heading_of, split_sections


def test_experience_heading():
    assert heading_of("Work Experience") == "experience"
    assert heading_of("PROFESSIONAL EXPERIENCE:") == "experience"


def test_other_headings():
    assert heading_of("Education") == "education"
    assert heading_of("Project Experience") == "projects"


def test_not_headings():
    assert heading_of("Project Manager") is None
    assert heading_of("Experience with Docker") is None
    assert heading_of("Software Engineer, Infosys, Jan 2020 - Present") is None


def test_split_sections():
    text = """Priya Sharma
priya@example.com
Education
B.Tech, 2016 - 2020
Work Experience
Engineer, Acme, Jan 2020 - Dec 2021
"""
    groups = split_sections(text)
    assert groups["header"] == ["Priya Sharma", "priya@example.com"]
    assert groups["education"] == ["B.Tech, 2016 - 2020"]
    assert groups["experience"] == ["Engineer, Acme, Jan 2020 - Dec 2021"]