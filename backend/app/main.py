from fastapi import FastAPI

from app.routers import auth

app = FastAPI(title="Wellbeing Portal API")
app.include_router(auth.router)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
