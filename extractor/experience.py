

import re
from datetime import date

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



MONTHS = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
          "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}


def to_month(text, as_of=None):
    text = text.strip().lower()

    if text in ("present", "current", "now"):
        if as_of is None:
            as_of = date.today()
        return as_of.year * 12 + as_of.month

    parts = text.split()
    month = MONTHS[parts[0][:3]]
    year = int(parts[1])
    return year * 12 + month



# DATE = r"[A-Za-z]{3,9}\.?\s+\d{4}"
MONTH = r"\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*"
DATE = MONTH + r"\.?\s+\d{4}"
RANGE = re.compile(
    rf"({DATE})\s*(?:-|–|—|to)\s*({DATE}|present|current|now)",
    re.IGNORECASE,
)

# def find_ranges(lines, as_of=None):
#     ranges = []
#     for line in lines:
#         for start, end in RANGE.findall(line):
#             ranges.append((to_month(start, as_of), to_month(end, as_of)))
#     return ranges

YEAR_RANGE = re.compile(
    r"\b((?:19|20)\d{2})\s*(?:-|–|—|to)\s*((?:19|20)\d{2}|present|current|now)\b",
    re.IGNORECASE,
)

def find_ranges(lines, as_of=None):
    ranges = []
    for line in lines:
        for start, end in RANGE.findall(line):
            ranges.append((to_month(start, as_of), to_month(end, as_of)))

        for start, end in YEAR_RANGE.findall(line):
            start_m = int(start) * 12 + 1         
            if end.isdigit():
                end_m = int(end) * 12             
            else:
                end_m = to_month(end, as_of)       
            ranges.append((start_m, end_m))
    return ranges

def total_years(ranges):
    if not ranges:
        return 0.0

    ranges = sorted(ranges)
    merged = [list(ranges[0])]

    for start, end in ranges[1:]:
        last = merged[-1]
        if start <= last[1]:
            last[1] = max(last[1], end)
        else:
            merged.append([start, end])

    months = 0
    for start, end in merged:
        months += end - start + 1

    return round(months / 12, 1)



def extract_years(text, as_of=None):
    sections = split_sections(text)
    lines = sections.get("experience", [])
    ranges = find_ranges(lines, as_of)
    return total_years(ranges)