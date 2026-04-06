from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routers import progress

Base.metadata.create_all(bind=engine)

app = FastAPI(title="LinguaFlash Progress Service")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(progress.router)

@app.get("/")
def root():
    return {"message": "LinguaFlash Progress Service funcionando"}
