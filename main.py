from server.api import users_api
from server.core.db import db
from fastapi import FastAPI
import asyncio

app = FastAPI(title="Safa Backend API")


@app.on_event("startup")
async def on_startup():
    loop = asyncio.get_event_loop()
    await db.initialize(loop)
    # mongo.initialize(loop)


app.include_router(users_api.router)


# app.include_router(tasks_api.router)


@app.get("/")
async def root():
    return {"message": "Safa backend is running!"}
