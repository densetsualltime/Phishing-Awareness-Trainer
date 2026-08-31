# Phishing Awareness Trainer

An interdisciplinary project (Computer Science + Psychology/Security Education)
built for the WSB University Interdisciplinary Project course.

## What it does

Users are shown 10 randomly selected simulated emails (a mix of phishing and
legitimate) and asked to classify each one. If they flag an email as
phishing, they also pick which warning signs ("red flags") they noticed.
The app gives instant feedback, explains the psychology behind each red
flag, and shows a dashboard of accuracy over time and which red flags are
most commonly missed.

## Why it's interdisciplinary

- **Computer science side:** Streamlit web app, SQLite persistence, data
  aggregation and charting.
- **Psychology / security-education side:** the email bank and feedback are
  built around known social-engineering triggers (urgency, authority,
  curiosity, fear, and greed), which is the same behavioral science real
  security-awareness training programs are based on.

## Tech stack (100% free)

- Python 3
- [Streamlit](https://streamlit.io) - web UI framework
- SQLite (built into Python) - local database, no server needed
- pandas - data handling for the dashboard charts

No paid APIs, no cloud services required. Everything runs locally.

## Running it

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open the local URL Streamlit prints (usually http://localhost:8501).

## Project structure

```
phishing-trainer/
├── app.py              # Streamlit app (UI + game logic)
├── db.py                # SQLite helper functions
├── data/
│   └── emails.json      # 20 hand-written simulated emails, tagged with red flags
├── requirements.txt
└── README.md
```

## Free hosting (optional)

The app can be deployed for free on [Streamlit Community Cloud](https://streamlit.io/cloud)
by connecting this repository - no credit card or paid tier required.

## Team

1. Yasser Alioui - 60692 - Backend / database
2. Mohamed el aid Boukhors - 59523 - Email content & psychology research
3. Mouloud Makhlouf - 60693 - Dashboard & data visualization
4. Sif eddine Dekoum - 60698 - Testing & documentation
