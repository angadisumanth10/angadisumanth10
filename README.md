# ETLFlow — Python ETL Web App

A lightweight, browser-based ETL (Extract → Transform → Load) pipeline built with **Python + Flask**. Upload a CSV or JSON file, apply transformation operations visually, and download the cleaned output.

---

## Features

| Stage | Capabilities |
|-------|-------------|
| **Extract** | CSV, JSON file upload (up to 16 MB) |
| **Transform** | Drop nulls · Rename columns · Filter rows · Add column · Cast types · Deduplicate |
| **Load** | Download transformed data as CSV |

---

## Project Structure

```
etl_webapp/
├── main.py                     # App entry point
├── requirements.txt
├── .gitignore
├── app/
│   ├── __init__.py             # App factory
│   ├── routes/
│   │   └── etl_routes.py       # REST API endpoints
│   ├── services/
│   │   └── etl_service.py      # ETL orchestration logic
│   └── utils/
│       └── transformers.py     # Pure transformation functions
├── templates/
│   └── index.html              # Single-page UI
├── uploads/                    # Temp upload dir (git-ignored)
└── tests/
    ├── test_transformers.py
    └── test_etl_service.py
```

---

## Quickstart

### 1. Clone & set up

```bash
git clone https://github.com/your-username/etl_webapp.git
cd etl_webapp
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run the app

```bash
python main.py
```

Open your browser at **http://localhost:5000**

### 3. Run tests

```bash
pytest tests/ -v
```

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/upload` | Extract: upload CSV/JSON file |
| `POST` | `/api/transform` | Transform: apply operations to records |
| `POST` | `/api/load` | Load: download transformed CSV |
| `POST` | `/api/pipeline` | Run full ETL in one request |

### Transform Operations

```json
[
  { "action": "drop_nulls",      "columns": ["email"] },
  { "action": "rename_columns",  "mapping": { "old": "new" } },
  { "action": "filter_rows",     "column": "age", "operator": ">", "value": "18" },
  { "action": "add_column",      "name": "full_name", "expression": "{first} {last}" },
  { "action": "change_dtype",    "column": "score", "dtype": "float" },
  { "action": "deduplicate",     "columns": ["email"] }
]
```

Supported operators for `filter_rows`: `==`, `!=`, `>`, `<`, `>=`, `<=`, `contains`

Supported dtypes for `change_dtype`: `int`, `float`, `str`, `bool`

---

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `UPLOAD_FOLDER` | `uploads/` | Directory for temporary uploads |
| `MAX_CONTENT_LENGTH` | `16 MB` | Max upload size |
| `secret_key` | *(change this!)* | Flask session secret |

Set via environment variables or edit `app/__init__.py` before deploying.

---

## Tech Stack

- **Python 3.11+**
- **Flask 3.x** — Web framework
- **pytest** — Testing

No database, no ORM, no heavy dependencies — just pure Python.

---

