

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-aa618df75bf34fbd919b85137e3d616c-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE0MjExODMsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjNGZhLTA4MDEtN2M4Ny1hZmIxLTBjNTc4NDkzMGFlNSJdfSwicnciOnsibnMiOlsiMDE5ZWM0ZmEtMDgwMS03Yzg3LWFmYjEtMGM1Nzg0OTMwYWU1Il19fSwicmlkIjoiMTBjNWQxNDctYTYzNy00YmJjLTgzNmQtYjVlNDYxMjBhMjk3In0.4MD6Lj9mVOU1M86Egmly9mFU4mWVuLuFdfeKpvmbC1ky7aLSJpGchNGPYyz7YnAO0o4S84Df38UNODaF4pZvDg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

