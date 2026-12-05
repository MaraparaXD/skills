FROM ghcr.io/astral-sh/uv:0.12.19@sha256:04d046b13e60d6bcec73cbc5e1cad25d680dea90c8573340950a0ac2d1aef424 AS uv

FROM python:3.14.7-slim-trixie@sha256:51dafde81dbdb6ebde285137a295cf18a47ca95234fe388a343719cb97305b3d AS dependencies
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
ENV UV_PROJECT_ENVIRONMENT=/opt/hub-venv UV_NO_MANAGED_PYTHON=1 UV_NO_CACHE=1 UV_COMPILE_BYTECODE=1
RUN uv sync --locked --no-dev --no-install-project

FROM python:3.14.7-slim-trixie@sha256:51dafde81dbdb6ebde285137a295cf18a47ca95234fe388a343719cb97305b3d
ARG HUB_REVISION=working-tree
LABEL org.opencontainers.image.source="https://github.com/MaraparaXD/skills" \
      org.opencontainers.image.revision=${HUB_REVISION}
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY --from=dependencies /opt/hub-venv /opt/hub-venv
COPY hub/ ./hub/
COPY catalog.json hub-policy.json integrations.json build-info.json ./
COPY skills/ ./skills/
COPY plugins/ ./plugins/
COPY scripts/smoke_mcp.py scripts/verify_container.py ./scripts/
RUN python -c 'import json, pathlib, sys; p = pathlib.Path("build-info.json"); info = json.loads(p.read_text()); info["revision"] = sys.argv[1]; p.write_text(json.dumps(info) + "\n")' "$HUB_REVISION"
RUN python -m compileall -q hub scripts
USER 10001:10001
ENTRYPOINT ["/opt/hub-venv/bin/python"]
CMD ["-m", "hub.server"]
