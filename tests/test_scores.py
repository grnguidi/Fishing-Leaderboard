import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool
from app.database import get_session
from app.main import app

@pytest.fixture
def client():
    # a fresh in-memory database for every test, so tests never affect each other
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)

    def get_test_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = get_test_session
    yield TestClient(app)
    app.dependency_overrides.clear()

def test_create_score(client):
    response = client.post("/scores", json={"player_name": "grn", "money": 150})
    assert response.status_code == 201
    data = response.json()
    assert data["player_name"] == "grn"
    assert data["money"] == 150
    assert "id" in data

def test_scores_are_sorted_highest_first(client):
    for name, money in [("a", 10), ("b", 300), ("c", 50)]:
        client.post("/scores", json={"player_name": name, "money": money})
    response = client.get("/scores")
    assert [s["money"] for s in response.json()] == [300, 50, 10]

def test_limit(client):
    for i in range(5):
        client.post("/scores", json={"player_name": f"p{i}", "money": i})
    assert len(client.get("/scores?limit=2").json()) == 2

def test_negative_money_is_rejected(client):
    response = client.post("/scores", json={"player_name": "cheater", "money": -5})
    assert response.status_code == 422

def test_empty_name_is_rejected(client):
    response = client.post("/scores", json={"player_name": "", "money": 5})
    assert response.status_code == 422

def test_get_missing_score_returns_404(client):
    assert client.get("/scores/999").status_code == 404

def test_delete_score(client):
    score_id = client.post("/scores", json={"player_name": "x", "money": 1}).json()["id"]
    assert client.delete(f"/scores/{score_id}").status_code == 204
    assert client.get(f"/scores/{score_id}").status_code == 404