from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.domain.errors import AlreadySubmitted, InvalidCredentials, NotFound
from app.controllers import auth_controller, checkin_controller, hr_controller

app = FastAPI(title="Wellbeing Portal API")
app.include_router(auth_controller.router)
app.include_router(checkin_controller.router)
app.include_router(hr_controller.router)

# Domain errors become HTTP answers here, in one place.
_STATUS_FOR_ERROR = {
    InvalidCredentials: status.HTTP_401_UNAUTHORIZED,
    NotFound: status.HTTP_404_NOT_FOUND,
    AlreadySubmitted: status.HTTP_409_CONFLICT,
}


def _respond_with_status(request: Request, error: Exception) -> JSONResponse:
    return JSONResponse(status_code=_STATUS_FOR_ERROR[type(error)], content={"detail": str(error)})


for error_class in _STATUS_FOR_ERROR:
    app.add_exception_handler(error_class, _respond_with_status)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
