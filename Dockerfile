# syntax=docker/dockerfile:1
FROM ghcr.io/prefix-dev/pixi:0.81.0@sha256:788ae451641666e2d1f79d3dbe35392dfc7e9b394b16a3acb75c347f3badb2ab

WORKDIR /app
ENV PHARMCOW_DATA_DIR=/app/data

# Dependencies first: source changes do not invalidate the env layer.
COPY pixi.toml pixi.lock ./
RUN pixi install --locked

COPY src ./src

RUN useradd --create-home --uid 10001 appuser \
    && mkdir -p /app/data \
    && chown -R appuser:appuser /app

USER appuser
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD pixi run python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=3)" || exit 1

CMD ["pixi", "run", "serve-prod"]
