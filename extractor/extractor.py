import json
import sys

from extractor.email_field import extract_email
from extractor.name import extract_name
from extractor.skills import extract_skills
from extractor.experience import extract_years


def extract(text, as_of=None):
    return {
        "name": extract_name(text),
        "email": extract_email(text),
        "total_years_experience": extract_years(text, as_of),
        "skills": extract_skills(text),
    }


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        text = f.read()
    print(json.dumps(extract(text), indent=2))