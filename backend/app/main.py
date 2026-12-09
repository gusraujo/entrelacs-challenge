from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.domain.errors import AlreadySubmitted, NotFound
from app.routers import auth, checkins, hr

app = FastAPI(title="Wellbeing Portal API")
app.include_router(auth.router)
app.include_router(checkins.router)
app.include_router(hr.router)


@app.exception_handler(NotFound)
def respond_not_found(_: Request, error: NotFound) -> JSONResponse:
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"detail": str(error)})


@app.exception_handler(AlreadySubmitted)
def respond_already_submitted(_: Request, error: AlreadySubmitted) -> JSONResponse:
    return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"detail": str(error)})


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
