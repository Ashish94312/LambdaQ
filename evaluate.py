import json
import os
import sys
from datetime import date

# SkillNER can give slightly different skills on each run, because Python
# shuffles sets. Restart once with a fixed seed so the numbers stay the same.
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)

from extractor.extractor import extract

# "Present" always means this date here, so the numbers never change
AS_OF = date(2026, 12, 25)


def clean(text):
    if text is None:
        return None
    text = text.lower()
    text = text.split("(")[0]  
    return " ".join(text.split())


def get_scores(correct, given, expected):
    if correct == 0:
        return 0, 0, 0
    precision = correct / given
    recall = correct / expected
    f1 = 2 * precision * recall / (precision + recall)
    return round(precision, 2), round(recall, 2), round(f1, 2)


# 1. read the correct answers
with open("data/labels.json", encoding="utf-8") as f:
    labels = json.load(f)

name_correct = 0
email_correct = 0
years_correct = 0

# how many times the tool gave an answer (not None)
name_given = 0
email_given = 0
years_given = 0

# how many resumes really have an answer in labels.json
name_expected = 0
email_expected = 0
years_expected = 0

skills_found = 0   # correct skills the tool found
skills_extra = 0   # wrong skills the tool added
skills_missed = 0  # correct skills the tool missed

results = []

# 2. run the tool on each resume and compare
for resume_id in labels:
    correct = labels[resume_id]

    with open("data/resumes/" + resume_id + ".txt", encoding="utf-8") as f:
        text = f.read()
    answer = extract(text, AS_OF)

    mistakes = 0

    if answer["name"] is not None:
        name_given += 1
    if correct["name"] is not None:
        name_expected += 1
    if answer["email"] is not None:
        email_given += 1
    if correct["email"] is not None:
        email_expected += 1
    if answer["total_years_experience"] is not None:
        years_given += 1
    if correct["total_years_experience"] is not None:
        years_expected += 1

    if clean(answer["name"]) == clean(correct["name"]):
        name_correct += 1
    else:
        mistakes += 1

    if clean(answer["email"]) == clean(correct["email"]):
        email_correct += 1
    else:
        mistakes += 1

    difference = abs(answer["total_years_experience"] - correct["total_years_experience"])
    if difference <= 0.5:
        years_correct += 1
    else:
        mistakes += 1

    tool_skills = set()
    for skill in answer["skills"]:
        tool_skills.add(clean(skill))

    correct_skills = set()
    for skill in correct["skills"]:
        correct_skills.add(clean(skill))

    found = tool_skills & correct_skills   
    extra = tool_skills - correct_skills   
    missed = correct_skills - tool_skills

    skills_found += len(found)
    skills_extra += len(extra)
    skills_missed += len(missed)


    mistakes += (len(extra) + len(missed)) / 5

    results.append({
        "id": resume_id,
        "mistakes": mistakes,
        "correct": correct,
        "answer": answer,
        "extra": sorted(extra),
        "missed": sorted(missed),
    })


total = len(labels)
print("Resumes:", total)

print()
print("Accuracy")
print("Name: ", name_correct, "/", total)
print("Email:", email_correct, "/", total)
print("Years:", years_correct, "/", total)

name_scores = get_scores(name_correct, name_given, name_expected)
email_scores = get_scores(email_correct, email_given, email_expected)
years_scores = get_scores(years_correct, years_given, years_expected)
skills_scores = get_scores(
    skills_found,
    skills_found + skills_extra,
    skills_found + skills_missed,
)

print()
print("Precision, recall, F1")
print("Name:  ", name_scores)
print("Email: ", email_scores)
print("Years: ", years_scores)
print("Skills:", skills_scores)



def get_mistakes(result):
    return result["mistakes"]


results.sort(key=get_mistakes, reverse=True)

print()
print("5 worst resumes")
for result in results[:5]:
    print()
    print(result["id"], "- mistakes:", round(result["mistakes"], 1))
    for field in ["name", "email", "total_years_experience"]:
        print("  ", field, "| correct:", result["correct"][field], "| tool:", result["answer"][field])
    print("   extra skills: ", result["extra"])
    print("   missed skills:", result["missed"])
