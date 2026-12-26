import spacy
from spacy.matcher import PhraseMatcher
# from spacy.matcherPhraPhraseMatcher,  PhraseMatcher
from skillNer.general_params import SKILL_DB
from skillNer.skill_extractor_class import Phrase, SkillExtractor

from extractor.experience import split_sections

_extractor = None

def get_extractor():
    global _extractor
    if _extractor is None:
        nlp = spacy.load("en_core_web_lg")
        matcher = PhraseMatcher(nlp.vocab)
        _extractor = SkillExtractor(nlp, SKILL_DB, PhraseMatcher)
    return _extractor


def extract_skills(text):
    # read only the skills section, if the resume has one
    sections = split_sections(text)
    if "skills" in sections:
        text = "\n".join(sections["skills"])

    # res = get_extractor().extract_skills(text)
    res = get_extractor().annotate(text)["results"]
    # print(f"Extracted skills: {res}")
    found = res["full_matches"] + res["ngram_scored"]

    skills = set()

    for m in found:
        # tried dropping low-score matches, F1 stayed at 0.73
        if m["score"] < 0.8:
            continue
        info = SKILL_DB.get(m["skill_id"])
        if info['skill_type'] == "Hard Skill":
            skills.add(info['skill_name'])
    return sorted(skills, key=lambda x: x.lower())




