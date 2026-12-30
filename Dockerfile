FROM python:3.12-slim

WORKDIR /app
COPY ployhq_mcp.py /app/ployhq_mcp.py

ENV PYTHONUNBUFFERED=1
ENV PLOYHQ_API_URL=https://api.ployhq.dev

ENTRYPOINT ["python3", "-u", "/app/ployhq_mcp.py"]
