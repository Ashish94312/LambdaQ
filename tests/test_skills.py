from extractor.skills import extract_skills

def names(text):
    return [s.lower() for s in extract_skills(text)]

def has(skills, word):
    return any(word in s for s in skills)

def test_finds_common_skills():
    s = names("Skills: Python, Docker, SQL, Kubernetes")
    assert has(s, "python")
    assert has(s, "docker")
    assert has(s, "sql")

def test_no_skills_in_plain_text():
    assert names("I live in Bengaluru and like cricket.") == []

def test_go_as_verb_is_not_skill():
    s = names("I like to go hiking on weekends.")
    assert not has(s, "go (programming)")