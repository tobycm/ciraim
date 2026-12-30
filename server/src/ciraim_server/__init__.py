from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from sqlmodel import Session, select

from ciraim_server.database import engine
from ciraim_server.model import User

app = FastAPI()


ph = PasswordHasher()


@app.get("/")
def read_root():
    return {"message": "Hello World"}


class UserLogin(BaseModel):
    username: str = Field(min_length=2, max_length=100)
    password: str = Field(min_length=6, max_length=100)


@app.post("/users")
def create_user(user: UserLogin):
    new_user = User(username=user.username, password_hashed=ph.hash(user.password))

    with Session(engine) as session:
        session.add(new_user)
        session.commit()

    return {"message": "User created"}


@app.post("/users/login")
def login_user(user: UserLogin):
    database_user_statement = select(User).where(User.username == user.username)
    with Session(engine) as session:
        database_user = session.exec(database_user_statement).first()

    if database_user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    try:
        ph.verify(database_user.password_hashed, user.password)
    except VerifyMismatchError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    return {"message": "User logged in"}


def main() -> None:
    print("Hello from ciraim-server!")

    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=6769)
