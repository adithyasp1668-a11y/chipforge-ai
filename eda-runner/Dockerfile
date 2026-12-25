FROM scratch AS source
COPY backend/app/services /backend/app/services
COPY verification /verification
COPY benchmarks/specifications /benchmarks/specifications
COPY eda-runner/*.py /
FROM debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends python3 iverilog verilator yosys graphviz util-linux && rm -rf /var/lib/apt/lists/*
COPY --from=source --chown=65534:65534 / /app/
USER 65534
CMD ["python3","-B","/app/worker.py"]
