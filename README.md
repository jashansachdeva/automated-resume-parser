# Automated Resume Parser

A Flask-based resume parsing application that extracts candidate details from PDF and DOCX resumes, categorizes skills and education, and stores candidate profiles in PostgreSQL.

## Features

- Upload PDF and DOCX resumes (10 MB maximum)
- Extract email and phone using regular expressions
- Detect person names with spaCy when its English model is installed
- Match technical skills using an editable keyword dictionary
- Extract education and experience section text
- Store candidate records in PostgreSQL
- Search by name, email, skills, or education
- View and delete candidate profiles
- Responsive recruitment dashboard

## Tech stack

Python, Flask, Flask-SQLAlchemy, PostgreSQL, spaCy, PDFPlumber, python-docx, Bootstrap.

## Requirements

- Python 3.10 or newer
- PostgreSQL 13 or newer
- pip

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/automated-resume-parser.git
cd automated-resume-parser
```

### 2. Create and activate a virtual environment

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

If the spaCy model is unavailable, the app still runs; name extraction uses a basic fallback.

### 4. Create the PostgreSQL database

Open PostgreSQL/pgAdmin and run:

```sql
CREATE DATABASE resume_parser;
```

### 5. Configure environment variables

Copy `.env.example` to `.env` and update the database username and password.

Example:

```env
SECRET_KEY=use-a-long-random-value
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/resume_parser
FLASK_DEBUG=true
```

Never commit `.env` to GitHub.

### 6. Run the application

```bash
python app.py
```

Open http://127.0.0.1:5000 in your browser. The application creates its table automatically when it starts.

## How it works

1. A user uploads a PDF or DOCX resume.
2. PDFPlumber or python-docx extracts its text.
3. spaCy attempts to identify a person's name.
4. Regular expressions find email and phone numbers.
5. A keyword dictionary matches skills.
6. Education and experience text is collected from relevant sections.
7. Flask-SQLAlchemy saves the extracted profile in PostgreSQL.
8. The dashboard lets users search, inspect, and delete candidate records.

## Project structure

```text
automated-resume-parser/
├── app.py
├── parser.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── database/
│   └── schema.sql
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   └── candidate.html
├── static/
│   └── css/
│       └── style.css
└── uploads/
```

## Limitations

- Scanned/image-only PDFs are not supported because OCR is not included.
- Name and section extraction are heuristic and should be reviewed by a recruiter.
- Skill detection is dictionary-based, not a trained classification model.
- The starter app stores the original filename, not a downloadable copy of the resume.
- This is an educational project, not an automated hiring decision system.

## Screenshots

Add screenshots of the dashboard, upload workflow, and candidate profile here after running the application.

## License

MIT
