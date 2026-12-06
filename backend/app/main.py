import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.database import init_db
from app.ml.predictor import predictor
from app.routes.predict import router as predict_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    predictor.load()
    yield


app = FastAPI(
    title="HealthTrack AI API",
    version="1.0.0",
    lifespan=lifespan,
)

allowed_origins = os.getenv(
    "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in allowed_origins if o.strip()],
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_request: Request, exc: RequestValidationError):
    # Extract clean user-facing message (e.g., "Please enter at least one symptom")
    errors = exc.errors()
    message = "Invalid request."
    if errors:
        raw_msg = str(errors[0].get("msg", message))
        message = raw_msg.removeprefix("Value error, ").strip()
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": message},
    )


@app.exception_handler(Exception)
async def global_exception_handler(_request: Request, _exc: Exception):
    # Never leak internal stack traces to clients
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Unable to predict conditions at this time"},
    )


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


app.include_router(predict_router)