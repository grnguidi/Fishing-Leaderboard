from datetime import datetime, timezone
from sqlmodel import Field, SQLModel

class ScoreBase(SQLModel):
    player_name: str = Field(min_length=1, max_length=20, index=True)
    money: int = Field(ge=0)

class Score(ScoreBase, table=True):
    """The database table."""
    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ScoreCreate(ScoreBase):
    """What the client sends. No id or date: the server sets those."""

class ScorePublic(ScoreBase):
    """What the API sends back."""
    id: int
    created_at: datetime