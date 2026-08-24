from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.v1.tenders import router as tenders_router
from src.core.config import get_settings
from src.exceptions import InvalidStatusTransitionError, TenderNotFoundError

settings = get_settings()

app = FastAPI(
    title="Tender Tracker",
    version="0.1.0",
)

if settings.cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


@app.exception_handler(TenderNotFoundError)
async def handle_tender_not_found(request: Request, exc: TenderNotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(InvalidStatusTransitionError)
async def handle_invalid_status_transition(
    request: Request,
    exc: InvalidStatusTransitionError,
) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(tenders_router)
