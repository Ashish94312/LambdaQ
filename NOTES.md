# Notes

## How I worked

I chose one simple method per field and tested each one separately.

The task is to extract four fields from a resume: name, email, years of experience and skills. I used a different method for each field. For the name, I used GLiNER, and for skills, I used SkillNER. Both are pre-trained models, so I used them directly. For years of experience, I split the resume into sections, took the Experience section and pulled the dates out of it with rules. My first version could not handle many different date formats, so I used AI to help fix the date parsing.


## Two decisions

### 1. Rules for years of experience, not a model

For years, I used rules instead of a model. A NER model like spaCy can find
dates, but it can't tell whether a date belongs to Experience or Education,
which date is the start and which is the end, or how to merge overlapping jobs.
Rules also give the same answer every time and are easy to explain.

### 2. Only the Skills section for skills, not the whole resume

For skills, SkillNER reads only the Skills section when there is one. Reading
the whole resume added junk, like "Component Object Model" from ".com" in
emails. This raised F1 from 0.47 to 0.73. The cost: skills mentioned only in
job descriptions are missed.

## Results

Run `python evaluate.py` to get these numbers.

| Field | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Name | 19/20 | 0.95 | 0.95 | 0.95 |
| Email | 19/20 | 1.0 | 0.95 | 0.97 |
| Years | 20/20 | 1.0 | 1.0 | 1.0 |
| Skills | - | 0.75 | 0.71 | 0.73 |

Skills is a list, so it has precision, recall and F1 instead of accuracy.

The date rules were improved after looking at these same 20 resumes, so expect
lower scores on new ones.

## The 5 worst failures

1. **Resume 014:** The email is written as "karthik.s [at] example [dot] com".
   There is no @ sign, so the regex finds nothing. The name also picked up an
   extra "karthik" from the next line.
2. **Resume 007:** "Skills: Kotlin, Java..." is on one line, so my code does not
   see it as a heading. It then reads the whole resume and adds junk skills.
3. **Resume 004:** The skills are right but the names differ. The label says CSS
   and React, but SkillNER returns "Cascading Style Sheets" and "React.js".
4. **Resume 010:** It says "no experience with Angular or Java", but both are
   returned as skills. The code does not understand "no".
5. **Resume 009:** Git became "Git Flow" and Blender became "Blender 3D", so they
   did not match the labels. Unity was missed.

## A change that did not help

I tried removing low-score skills: any SkillNER match with a score below 0.8 was
dropped. F1 was 0.73 before and 0.73 after. The filter is still in `extractor/skills.py` for
reference.

## What is weak or unfinished

Years was the hardest field. Dates came in many formats, jobs could overlap, and
dates in Projects and Education had to be left out. I fixed these one by one
while testing on the 20 resumes. So the years code was adjusted to this set, and
its 100% likely overstates how it does on new resumes.

## With another day

1. Test on new resumes that I did not look at while writing the code.
2. Add PDF input, because most real resumes are PDFs.
3. Match different names for the same skill, like "React" and "React.js".
