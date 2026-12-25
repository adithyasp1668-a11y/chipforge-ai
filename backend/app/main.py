from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from .routes.api import api
from .auth import auth, session, throttle

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@app.middleware("http")
async def protect(request, call_next):
    path = request.url.path
    if request.method == "POST" and request.headers.get("x-chipforge") != "local":
        return JSONResponse({"error": "Invalid request"}, 403)
    if path.startswith("/api/"):
        entry = session(request)
        if not entry:
            return JSONResponse({"error": "Sign in again to continue."}, 401)
        request.state.owner = entry["user"]["id"]
        request.state.preview = entry["user"].get("preview", False)
        if request.state.preview:
            if path not in {"/api/catalog", "/api/benchmark", "/api/projects", "/api/verify"}:
                return JSONResponse({"error": "AI requires owner approval."}, 403)
            if request.method == "POST":
                try:
                    throttle((request.state.owner, "preview"), 6)
                    throttle(("all-preview", path), 20)
                except HTTPException as exc:
                    return JSONResponse({"error": exc.detail}, 429)
        if path in ("/api/agnes", "/api/extract", "/api/assistant", "/api/verify"):
            try:
                throttle((request.state.owner, "tools"), 24)
            except HTTPException as exc:
                return JSONResponse({"error": exc.detail}, 429)
    response = await call_next(request)
    response.headers.update(
        {
            "Cache-Control": "no-store",
            "X-Frame-Options": "DENY",
            "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "no-referrer",
            "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'self'",
        }
    )
    return response


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return JSONResponse({"error": "Invalid request fields or size."}, 422)


@app.exception_handler(ValueError)
async def error(request, exc):
    return JSONResponse({"error": str(exc)}, 400)


@app.get("/health")
def health():
    return {"studio": "ready"}


app.include_router(auth)
app.include_router(api)
app.mount("/", StaticFiles(directory="frontend/dist", html=True))
