from fastapi import FastAPI
from app.database.db import (Base, engine)
from app.routes.auth_routes import router

from app.models.user import User


Base.metadata.create_all(bind=engine)

app = FastAPI(title="WorkMind AI")
app.include_router(router)

@app.get("/")
async def root():
    return {"message": "WorkMind AI Backend is running!"}   
