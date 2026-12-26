# LambdaQ

Extracts name, email, years of experience and skills from plain-text resumes.

## Setup

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

From the repo root:

```
python main.py data/resumes/001.txt
```

Tests:

```
pytest
```
