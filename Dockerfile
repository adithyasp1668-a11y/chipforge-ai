FROM scratch AS appfiles
COPY backend /backend
COPY verification /verification
COPY benchmarks /benchmarks
COPY frontend/dist /frontend/dist
FROM debian:trixie-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN apt-get update && apt-get install -y --no-install-recommends python3-fastapi python3-httpx python3-psycopg libpq5 python3-uvicorn ca-certificates && rm -rf /var/lib/apt/lists/* && mkdir /data && chown 65534 /data
COPY --from=appfiles --chown=65534:65534 / /app/
USER 65534
CMD ["python3","-B","-m","uvicorn","backend.app.main:app","--host","0.0.0.0","--port","8080"]
