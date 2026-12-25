import re
from collections import Counter
from datetime import date, datetime

import dateparser

SECTIONS = {
    "projects": {"project", "projects"},
    "education": {"education", "academic", "academics", "qualifications",
                  "studied"},
    "skills": {"skill", "skills", "technologies", "tools", "use"},
    "experience": {"experience", "experiences", "employment", "history",
                   "internship", "internships", "worked"},
    "other": {"certifications", "achievements", "awards", "summary",
              "objective", "languages", "interests", "references",
              "volunteer", "volunteering", "hobbies", "highlights",
              "profile"},
}

# Words that may appear in a heading without deciding its section,
# e.g. "Work Experience", "Experience Details", "Where I have worked".
EXTRA = {"work", "key", "professional", "personal", "technical",
         "career", "background", "and", "details", "where", "what",
         "i", "have"}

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


COLUMN_GAP = re.compile(r"\S(\s{3,})\S")


def split_columns(lines):
    """Split a two-column layout into left column lines, then right column lines.

    A line belongs to a two-column layout when a run of 3+ spaces separates
    two pieces of text. The right column starts at the most common start
    position of those pieces. Needs at least 3 such lines, else lines are
    returned unchanged.
    """
    starts = []
    for line in lines:
        match = COLUMN_GAP.search(line)
        if match:
            starts.append(match.end(1))
    if len(starts) < 3:
        return lines

    col = Counter(starts).most_common(1)[0][0]
    left, right = [], []
    for line in lines:
        # Split only where the column boundary sits in a gap of spaces,
        # so long left-column lines are not cut mid-word.
        if len(line) > col and not line[max(0, col - 3):col].strip():
            left.append(line[:col].rstrip())
            right.append(line[col:].strip())
        else:
            left.append(line)
    return left + right


def split_sections(text):
    grp = {}
    current_section = "header"

    for line in split_columns(text.splitlines()):
        line = line.strip()
        if not line:
            continue

        name = heading_of(line)
        if name:
            current_section = name
            continue

        grp.setdefault(current_section, []).append(line)

    return grp


PRESENT_WORDS = ("present", "current", "now", "till date", "to date")

DATE_SETTINGS = {
    "PREFER_DAY_OF_MONTH": "first",
    "DATE_ORDER": "MDY",
    "REQUIRE_PARTS": ["month", "year"],
}


def _as_of_month(as_of):
    if as_of is None:
        as_of = date.today()
    return as_of.year * 12 + as_of.month


def _expand_short_year(text, as_of):
    """Jan'23 -> Jan 2023. Two-digit years up to as_of's year are 20xx."""
    year = (as_of or date.today()).year

    def repl(match):
        yy = int(match.group(1))
        full = 2000 + yy if 2000 + yy <= year else 1900 + yy
        return f" {full}"

    return re.sub(r"\s*['’]\s*(\d{2})\b", repl, text)


def to_month(text, as_of=None):
    """Turn a date string into a month index (year * 12 + month).

    Handles present-words, month names (Jan 2020, Sept. 2021, March 2021),
    numeric MM/YYYY and Jan'23. Returns None if the text is not a date.
    """
    text = " ".join(text.lower().split())

    if text in PRESENT_WORDS:
        return _as_of_month(as_of)

    text = _expand_short_year(text, as_of)
    settings = dict(DATE_SETTINGS)
    if as_of is not None:
        settings["RELATIVE_BASE"] = datetime(as_of.year, as_of.month, as_of.day)
    parsed = dateparser.parse(text, languages=["en"], settings=settings)
    if parsed is None:
        return None
    return parsed.year * 12 + parsed.month


MONTH = r"\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?"
MONTH_YEAR = MONTH + r"\s*(?:\d{4}|['’]\s*\d{2})\b"
NUMERIC = r"\b(?:0?[1-9]|1[0-2])/\d{4}\b"
YEAR = r"\b(?:19|20)\d{2}\b"
PRESENT = r"\b(?:present|current|now|till\s+date|to\s+date)\b"
SEP = r"\s*(?:-|–|—|to)\s*"

POINT = rf"(?:{MONTH_YEAR}|{NUMERIC})"
RANGE = re.compile(rf"({POINT}){SEP}({POINT}|{PRESENT})", re.IGNORECASE)
YEAR_RANGE = re.compile(rf"({YEAR}){SEP}({YEAR}|{PRESENT})", re.IGNORECASE)

# Range lines that are not work, even inside an experience section.
NOT_WORK = re.compile(r"\b(?:career\s+break|sabbatical)\b", re.IGNORECASE)


def find_ranges(lines, as_of=None):
    ranges = []
    for line in lines:
        if NOT_WORK.search(line):
            continue

        found = False
        for start, end in RANGE.findall(line):
            start_m, end_m = to_month(start, as_of), to_month(end, as_of)
            if start_m is not None and end_m is not None:
                ranges.append((start_m, end_m))
                found = True
        if found:
            continue

        # Year-only range: "2022 - 2025" counts Jan 2022 .. Dec 2024,
        # "2021 - Present" counts Jan 2021 .. as_of month.
        for start, end in YEAR_RANGE.findall(line):
            start_m = int(start) * 12 + 1
            if end.isdigit():
                end_m = int(end) * 12
            else:
                end_m = _as_of_month(as_of)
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


STATED_YEARS = re.compile(
    r"\b(\d{1,2}(?:\.\d)?)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?experience\b",
    re.IGNORECASE,
)


def stated_years(text):
    """Years the resume states in prose, e.g. "I have 4 years of experience"."""
    match = STATED_YEARS.search(text)
    if match:
        return float(match.group(1))
    return None


def extract_years(text, as_of=None):
    sections = split_sections(text)
    lines = sections.get("experience", [])
    ranges = find_ranges(lines, as_of)
    if ranges:
        return total_years(ranges)

    # No dated jobs: fall back to a stated figure, but only when the resume
    # has no experience section at all (a section without dates, e.g. only
    # projects or education, means 0).
    if "experience" not in sections:
        stated = stated_years(text)
        if stated is not None:
            return stated
    return 0.0
