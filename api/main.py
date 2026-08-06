from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes.applications import router
from api.routes.auth import router as auth_router
from config import FRONTEND_ORIGINS
from database.db import initialize_database

app = FastAPI(
    title="AI Job Application Agent API",
    version="1.0"
)

initialize_database()

# Allow the React frontend to access the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(router)

@app.get("/")
def home():
    return {
        "message": "AI Job Application Agent API running"
    }
