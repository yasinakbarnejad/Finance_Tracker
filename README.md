# Finance Manager

A personal finance web app built with FastAPI, Pandas and Plotly. Track incomes and expenses, manage a small investment portfolio, and view reports, all with Jalali (Persian) date support.

> **Status:** learning project. It is meant to run locally for a single user. See [Known limitations](#known-limitations) before hosting it anywhere.

## Features

- **Accounts:** sign up and log in (stored locally in JSON).
- **Transactions:** log incomes and expenses with a Persian date picker. Dates are converted from Jalali to Gregorian for storage.
- **Custom categories:** add your own income and expense categories in Settings.
- **Investments:** search funds, buy and sell units, and track what you spent against current value. Fund data comes from [fipiran.ir](https://fipiran.ir).
- **Reports (Plotly):**
  - Monthly income vs. expense, plus expense and income pie charts by category.
  - Annual version of the same charts.
  - Net worth over time from a chosen date.
- **No frontend framework:** plain HTML, Jinja2 and CSS.

## Tech stack

| Area | Tools |
|---|---|
| Backend | Python 3.10+, FastAPI, Uvicorn |
| Data processing | Pandas |
| Charts | Plotly Express |
| Templates | Jinja2 |
| Storage | JSON (users) and CSV (transactions) |
| Dates | jdatetime |

## Project structure

```
finance-tracker/
├── app/
│   ├── main.py            # FastAPI app and routes
│   ├── user.py            # User model and JSON persistence
│   ├── transaction.py     # Transaction model and CSV writing
│   ├── investment.py      # Investment model and fund data fetching
│   ├── report.py          # Monthly, Annual and Net report builders
│   ├── util.py            # Date conversion helpers
│   ├── templates/         # Jinja2 pages
│   ├── static/            # CSS and images
│   └── data/              # Runtime data (git-ignored)
├── requirements.txt
├── .gitignore
└── LICENSE
```

Adjust the file names above if your layout differs.

## Getting started

```bash
git clone https://github.com/yasinakbarnejad/<repo-name>.git
cd <repo-name>

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
mkdir -p app/data/trans          # runtime data folders

uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000, sign up, and add your first transaction.

### Requirements

`fastapi`, `uvicorn`, `jinja2`, `python-multipart`, `pandas`, `plotly`, `jdatetime`, `requests`

## Usage

1. **Sign up** with a name, username, password and starting net worth (in Toman).
2. **Dashboard:** add an expense or income, choose a category and pick a Jalali date.
3. **Settings:** add your own categories.
4. **Investment:** search a fund by name, then buy or sell.
5. **Report:** choose Monthly, Annual or Net worth, then submit.

## Known limitations

- **Passwords are stored in plaintext** in `data/users.json`. Don't use a real password.
- **One global logged-in user:** the app keeps a single `main_user` in memory, so everyone hitting the server shares one session. It is only suitable for local, single-user use.
- **File-based storage:** JSON and CSV files, with no locking and no concurrent-write safety.
- **Fund data depends on fipiran.ir** being reachable.

## Roadmap

- Move storage to PostgreSQL.
- Hash passwords and add real session handling.
- Improve the frontend.

## License

MIT. See [LICENSE](LICENSE).

## Author

Yasin Akbarnejad, [github.com/yasinakbarnejad](https://github.com/yasinakbarnejad)
