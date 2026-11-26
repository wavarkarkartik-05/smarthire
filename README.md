# SmartHire: AI-Based Resume and Job Matching System

SmartHire reads a candidate's PDF resume, detects their skills, compares them with job
requirements and recommends the 5 best-matching jobs. It shows a match percentage plus the
skills the candidate **has** and the skills they are **missing**.

**Tech stack:** Python, Streamlit, SQLite (SQL), scikit-learn (TF-IDF and cosine similarity), pypdf.

## Features

| # | Feature | Where |
|---|---------|-------|
| 1 | Candidate profile creation | Candidates, "Create profile" |
| 2 | Add and display job listings | Jobs |
| 3 | Upload PDF resume and extract skills | Candidates, "Create profile" |
| 4 | Compare candidate skills with job requirements | Job Matching |
| 5 | Job matching percentage | Job Matching |
| 6 | Top 5 recommended jobs | Job Matching |
| 7 | Matching and missing skills | Job Matching (green and red chips) |

Extras: dashboard charts, "skills to learn next" summary, duplicate-email protection, unit tests.

## Folder structure

```
smarthire/
├── app.py                  # Entry point: page config, sidebar navigation
├── config.py               # Settings: DB path, top-N, score weights
├── requirements.txt
├── README.md
├── .streamlit/config.toml  # Light theme colours
├── database/
│   ├── schema.sql          # CREATE TABLE statements
│   ├── connection.py       # SQLite connection helper + init_db()
│   ├── candidates.py       # SQL for the candidates table
│   ├── jobs.py             # SQL for the jobs table
│   └── seed.py             # Sample job listings
├── services/               # Business logic (no Streamlit code in here)
│   ├── skill_extractor.py  # Skills dictionary + regex matching
│   ├── resume_parser.py    # PDF -> text
│   └── matcher.py          # TF-IDF, cosine similarity, scoring
├── views/                  # One file per page
│   ├── dashboard.py
│   ├── candidates.py
│   ├── jobs.py
│   └── matching.py
├── ui/styles.py            # CSS and skill chips
├── sample_data/sample_resume.pdf
├── tests/test_core.py
└── data/                   # smarthire.db is created here on first run
```

## Setup and run

```bash
# 1. (recommended) create a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. install dependencies
pip install -r requirements.txt

# 3. start the app
streamlit run app.py
```

Open http://localhost:8501. The database file is created automatically on first run.

Tested with Python 3.12, Streamlit 1.67, scikit-learn 1.9, pypdf 6.17.

## Demo script (about 3 minutes)

1. **Dashboard:** click *Load sample jobs* (10 listings).
2. **Candidates:** upload `sample_data/sample_resume.pdf`. Skills are detected automatically. Add a name and email, then save.
3. **Job Matching:** select the candidate. Show the top 5 jobs, the green/red skill chips and the *Skills to learn next* list.
4. **Jobs:** add a new job and go back to Job Matching to show the ranking change.

## How the matching works

```
final score = 0.7 x skill coverage + 0.3 x text similarity
```

* **Skill coverage** = job skills the candidate has / job skills required. Easy to explain to a recruiter.
* **Text similarity** = cosine similarity between TF-IDF vectors of the candidate text (skills + resume) and the job text (title + skills + description). It rewards related wording that exact skill matching would miss.
* The weights live in `config.py`.

## Run the tests

```bash
pip install pytest
python -m pytest -q
```

## Design decisions (good interview talking points)

* **Layered structure:** `views` (UI) calls `services` (logic) and `database` (SQL). Services never import Streamlit, so they are easy to test.
* **Parameterised SQL** (`?` placeholders) prevents SQL injection. Rows are read by column name.
* **Skills stored as comma-separated text** to keep the schema simple.
* **Rule-based skill extraction** is predictable and explainable, and avoids needing training data.
* **User text is HTML-escaped** before being shown in custom HTML (XSS safety).

## Known limitations and next steps

* Skills are detected only if they are in the dictionary in `services/skill_extractor.py`. Add more there.
* Scanned (image-only) PDFs have no text. They would need OCR (for example Tesseract).
* The word "excel" can be a false positive when used as a verb.
* TF-IDF matches words, not meaning. Sentence embeddings (for example `sentence-transformers`) would capture synonyms.
* Next steps: normalise skills into `skills` and `candidate_skills` tables (many-to-many), add user login, export results to CSV.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `streamlit: command not found` | Activate your virtual environment, or run `python -m streamlit run app.py` |
| `ModuleNotFoundError` | Run commands from inside the `smarthire` folder after `pip install -r requirements.txt` |
| "No text found" after upload | The PDF is probably a scan. Add skills manually |
| Want a clean start | Stop the app and delete `data/smarthire.db` |
