!tests

Fishing Leaderboard API

A REST API that stores and ranks player scores for my Godot game Incremental Fishing. The game sends a player's money total when they sell their catch, and anyone can fetch the top scores.

Live API docs: https://fishing-leaderboard.onrender.com/docs (hosted on a free plan, so the first request after a quiet period can take up to a minute while the server wakes up)

Built with Python 3.13, FastAPI, SQLModel and PostgreSQL, tested with pytest and GitHub Actions.

Endpoints
Method	URL	What it does	Success
GET	/	Health check	200
POST	/scores	Submit a score: {"player_name": "grn", "money": 150}	201
GET	/scores?limit=10	Top scores, highest first (limit 1–100, default 10)	200
GET	/scores/{id}	One score	200, or 404 if missing
DELETE	/scores/{id}	Delete a score	204, or 404 if missing

Invalid data, such as negative money or an empty or over-20-character name, is rejected with 422 and a message saying what's wrong.

Run it locally
bash
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload

Then open http://127.0.0.1:8000/docs to try every endpoint in the browser. Locally it uses a SQLite file; set the DATABASE_URL environment variable to use PostgreSQL instead.

Run the tests:

bash
python -m pytest
Project structure
text
app/
├── main.py       endpoints and app setup
├── models.py     data models and validation rules
└── database.py   database connection and sessions
tests/
└── test_scores.py
requests.http     example requests (VS Code REST Client)
Design decisions
Separate input and output models. ScoreCreate is what clients may send, ScorePublic is what the API returns, and Score is the database table. Clients can't set their own id or timestamp, and the response never leaks fields by accident.
Validation at the edge. Rules like money >= 0 live on the model, so bad data is rejected before any endpoint code runs.
Dependency injection for the database. Endpoints receive a session through FastAPI's Depends. The tests use this to swap in a fresh in-memory database for every test, so they're fast and never affect each other.
Configuration through environment variables. The same code runs on SQLite locally and PostgreSQL in production; only DATABASE_URL changes.
Tests for failure cases, not just the happy path. The suite checks sorting, limits, validation errors and 404s, and runs on every push.
Planned improvements
API key required for submitting and deleting scores, to prevent fake scores
PATCH /scores/{id} to update a player's score instead of adding a new one
Rate limiting
Docker image