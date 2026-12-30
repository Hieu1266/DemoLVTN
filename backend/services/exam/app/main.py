from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import init_db
from app.api.v1.routers import api_router

from app.pod_name_middleware import PodNameMiddleware
from fastapi.concurrency import run_in_threadpool
from app.core.paper_cache import invalidate

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Chạy khởi tạo database khi service start
    init_db()
    yield


app = FastAPI(
    title="Exam Microservice",
    lifespan=lifespan
)
app.add_middleware(PodNameMiddleware)

if settings.all_cors_origins():
    app.add_middleware(
        CORSMiddleware,
        # allow_origins=settings.all_cors_origins(),
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

@app.middleware("http")
async def drop_paper_cache(request, call_next):
    response = await call_next(request)
    if (
        request.method in ("POST", "PUT", "PATCH", "DELETE")
        and request.url.path.startswith(("/api/v1/exams", "/api/v1/questions"))
        and response.status_code < 400
    ):
        await run_in_threadpool(invalidate)
    return response


app.include_router(api_router, prefix="/api/v1")