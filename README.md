# CST1510 Data App

A small Streamlit app for loading, exploring and managing the project's data. Users can register, log in, and ask an optional AI assistant questions about a short summary of the data.

## Run it

```text
python -m pip install -r requirements.txt
python load_data.py
streamlit run main.py
```

To use the Ask AI page, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and add your provider key. The real secrets file is private and must never be uploaded.

Run the automated checks from this folder:

```text
python -m pytest
```

## Project files

| File | Job |
|---|---|
| `fetch_data.py` | Gets the data and saves it to `DATA/raw.csv`. |
| `load_data.py` | Copies the CSV and any legacy user records into SQLite. |
| `main.py` and `pages/` | Streamlit login, data, dashboard, management and AI pages. |
| `app_model/db.py` | Connects to the project database. |
| `app_model/schema.py` | Creates the user table. |
| `app_model/users.py` | Password hashing, registration, login and user SQL. |
| `app_model/records.py` | Reads, searches, adds, edits and deletes records. |
| `app_model/session.py` | Remembers who is logged in for the browser session. |
| `app_model/ai.py` | Sends a data summary and chat history to the selected AI provider. |
| `tests/` | Checks the project without using the real network or API key. |
