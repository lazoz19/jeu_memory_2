from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel, Field, Session, create_engine, select
from typing import Annotated, Optional, List

engine = create_engine("sqlite:///./scores.db", echo=False, connect_args={"check_same_thread": False})

class Score(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)


def get_session():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]


app = FastAPI(title="Score API (SQLModel)")

# Configuration du middleware CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Autorise toutes les origines, à restreindre en production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.on_event("startup")
def on_startup():
    # In production you'd run Alembic migrations instead; for now simple create.
    SQLModel.metadata.create_all(engine)

@app.get("/scores", response_model=List[Score])
def list_scores(session: SessionDep, limit: int = 50):
    stmt = select(Score).limit(limit)
    return session.exec(stmt).all()

class ScoreCreate(SQLModel):
    name: str

@app.post("/scores", response_model=Score, status_code=201)
def create_score(data: ScoreCreate, session: SessionDep):
    obj = Score(**data.model_dump())
    session.add(obj)
    session.commit()
    session.refresh(obj)
    return obj
