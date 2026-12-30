FROM python:3.12-slim

LABEL io.modelcontextprotocol.server.name="io.github.coreyhauer/ployhq-mcp"
LABEL org.opencontainers.image.source="https://github.com/coreyhauer/ployhq-mcp"
LABEL org.opencontainers.image.description="Official zero-dependency MCP server for PloyHQ agent-first app hosting"
LABEL org.opencontainers.image.licenses="MIT"

WORKDIR /app
COPY ployhq_mcp.py /app/ployhq_mcp.py

ENV PYTHONUNBUFFERED=1
ENV PLOYHQ_API_URL=https://api.ployhq.dev

ENTRYPOINT ["python3", "-u", "/app/ployhq_mcp.py"]
