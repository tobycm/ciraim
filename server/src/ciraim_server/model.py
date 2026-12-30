from sqlmodel import Field, SQLModel


class Score(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    user_id: int
    score: int


class User(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    username: str
    password_hashed: str
