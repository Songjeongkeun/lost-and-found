"""FastAPI 앱: API, /health, /version, 그리고 빌드된 React 화면 제공."""
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .routers import items
from .schemas import ApiError

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DIST = ROOT / "frontend" / "dist"

PLACEHOLDER_HTML = (
    "<!doctype html><html lang='ko'><head><meta charset='utf-8'>"
    "<title>사내 분실물 센터</title></head><body>"
    "<h1>사내 분실물 센터</h1>"
    "<p>화면이 아직 빌드되지 않았습니다. frontend 폴더에서 npm run build 를 실행하세요.</p>"
    "</body></html>"
)

FAVICON_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'>"
    "<rect width='16' height='16' rx='3' fill='#2f5bea'/></svg>"
)


def create_app(dist_dir: str | Path | None = None) -> FastAPI:
    dist = Path(dist_dir or os.environ.get("FRONTEND_DIST") or DEFAULT_DIST)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        port = os.environ.get("PORT", "8000")
        print(f"사내 분실물 센터 접속 주소: http://localhost:{port}", flush=True)
        yield

    app = FastAPI(title="사내 분실물 센터", lifespan=lifespan)

    @app.exception_handler(ApiError)
    async def api_error_handler(_: Request, exc: ApiError):
        body = {"detail": exc.message}
        if exc.field:
            body["field"] = exc.field
        return JSONResponse(status_code=exc.status, content=body)

    @app.exception_handler(RequestValidationError)
    async def validation_handler(_: Request, exc: RequestValidationError):
        return JSONResponse(status_code=422, content={"detail": "요청 값을 확인해 주세요"})

    app.include_router(items.router)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/version")
    def version():
        return {"sha": os.environ.get("GIT_SHA", "unknown")}

    @app.get("/favicon.ico", include_in_schema=False)
    def favicon():
        return Response(
            content=FAVICON_SVG,
            media_type="image/svg+xml",
            headers={"Cache-Control": "public, max-age=86400"},
        )

    assets = dist / "assets"
    if assets.is_dir():
        app.mount("/assets", StaticFiles(directory=assets), name="assets")

    @app.get("/", include_in_schema=False)
    def index():
        index_file = dist / "index.html"
        if index_file.is_file():
            return FileResponse(index_file)
        return HTMLResponse(PLACEHOLDER_HTML)

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))
