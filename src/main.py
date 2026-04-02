import logging
import sys
import time
import uvicorn

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.core.config import settings
from src.dependencies.container import Container
from src.entrypoints.http.v1.rest.routes import router as api_router


def create_app() -> FastAPI:
    
    container = Container()
    
    app = FastAPI(
        title="SMART-APP-Refactor",
        version=settings.VERSION,
        docs_url="/docs",
        redoc_url="/redoc"
    )
    app.container = container

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 註冊路由
    app.include_router(api_router, prefix=settings.BASE_PREFIX)

    # 全域異常處理
    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"message": exc.detail}
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        logging.error(f"Unexpected error: {str(exc)}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={"message": "Internal server error", "detail": str(exc)}
        )

    # 中繼層：處理時間與日誌
    @app.middleware("http")
    async def add_process_time_header(request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(round(process_time, 4))
        return response

    return app


app = create_app()


if __name__ == "__main__":
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=settings.FASTAPI_PORT,
        workers=settings.WORKER_COUNT,
        reload=settings.SERVICE_DEBUG,
        root_path=settings.BASE_PATH,
    )
