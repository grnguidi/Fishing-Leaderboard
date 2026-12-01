from contextlib import asynccontextmanager
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Session, select
from app.database import create_db_and_tables, get_session
from app.models import Score, ScoreCreate, ScorePublic
SessionDep = Annotated[Session, Depends(get_session)]
from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()  # runs once when the server starts
    yield

app = FastAPI(title="Incremental Fishing Leaderboard", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # later, replace with your game's exact URL
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def health():
    return {"status": "ok"}

@app.post("/scores", response_model=ScorePublic, status_code=201)
def create_score(score: ScoreCreate, session: SessionDep):
    db_score = Score.model_validate(score)
    session.add(db_score)
    session.commit()
    session.refresh(db_score)
    return db_score

@app.get("/scores", response_model=list[ScorePublic])
def list_scores(session: SessionDep, limit: Annotated[int, Query(ge=1, le=100)] = 10):
    statement = select(Score).order_by(Score.money.desc()).limit(limit)
    return session.exec(statement).all()

@app.get("/scores/{score_id}", response_model=ScorePublic)
def get_score(score_id: int, session: SessionDep):
    score = session.get(Score, score_id)
    if not score:
        raise HTTPException(status_code=404, detail="Score not found")
    return score

@app.delete("/scores/{score_id}", status_code=204)
def delete_score(score_id: int, session: SessionDep):
    score = session.get(Score, score_id)
    if not score:
        raise HTTPException(status_code=404, detail="Score not found")
    session.delete(score)
    session.commit()