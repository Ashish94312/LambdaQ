

import re

SECTIONS = {
    "projects": {"project", "projects"},
    "education": {"education", "academic", "academics", "qualifications"},
    "skills": {"skill", "skills", "technologies"},
    "experience": {"experience", "experiences", "employment", "history",
                   "internship", "internships"},
    "other": {"certifications", "achievements", "awards", "summary",
              "objective", "languages", "interests", "references"},
}


EXTRA = {"work", "key", "professional", "personal", "technical",
         "career", "background", "and"}

ALLOWED = set(EXTRA)
for words in SECTIONS.values():
    ALLOWED = ALLOWED | words

def heading_of(line):
    words = re.findall(r"[a-z]+", line.lower())


    if not words or len(words) > 4 or re.search(r"\d", line):
        return None

    for word in words:
        if word not in ALLOWED:
            return None

    for name, section_words in SECTIONS.items():
        for word in words:
            if word in section_words:
                return name
    return None





def  split_sections(text):

    grp = {}

    lines = text.splitlines()

    current_section = "header"
    for line in lines:
        line = line.strip()
        if not line:
            continue


        name = heading_of(line)

        if name: 
            current_section = name
            continue

        grp.setdefault(current_section, []).append(line)

        # if line.endswith(":"):
        #     current_section = line[:-1].strip()
        #     grp[current_section] = []
        # elif current_section is not None:
        #     grp[current_section].append(line)





    return grp
