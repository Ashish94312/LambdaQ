# LambdaQ

Extracts name, email, years of experience and skills from plain-text resumes.

| Field | Method |
|---|---|
| Name | GLiNER model (runs locally) |
| Email | Regex |
| Years of experience | Rules: finds job dates and counts overlapping months once |
| Skills | SkillNER, a skill list matcher |

## Setup

Needs Python 3.11.

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, use `.venv\Scripts\activate` instead of the second line.

The first run downloads the GLiNER model, so it needs internet and takes longer.

## Run

From the repo root:

```
python main.py data/resumes/001.txt
```

This prints JSON with `name`, `email`, `total_years_experience` and `skills`.

## Evaluation

One command reproduces all the numbers:

```
python evaluate.py
```

It runs the tool on the 20 resumes in `data/resumes`, compares the answers with
`data/labels.json`, and prints the scores and the 5 worst resumes.

"Present" is fixed to 25 December 2026 in the evaluation, so the numbers do not
change over time. A year is correct if it is within 0.5 of the label.

The results are in `NOTES.md`.

## Tests

```
pytest
```
