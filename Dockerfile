# Runtime image only — no compiled assets, so a single stage is enough.
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 EPIPHYTE_REQUIRE_EXISTING=1
WORKDIR /app

# Dependency layer first, so it stays cached across rebuilds that only touch
# source. Installs the exact set captured from the running production image
# (requirements.lock), so a rebuild months later cannot silently pick up
# different transitive dependencies.
COPY requirements.lock .
RUN pip install --no-cache-dir -r requirements.lock

COPY . .

# Keep the code root-owned, readable even with a restrictive checkout
# umask. Only the data directory belongs to the non-root runtime user.
RUN groupadd --gid 1000 appuser \
    && useradd --no-log-init --create-home --uid 1000 --gid appuser appuser \
    && chmod -R a+rX,go-w /app \
    && install -d -o appuser -g appuser -m 0700 /app/data
USER appuser

# storage.py's DEFAULT_DB_PATH ("epiphyte.db") is resolved relative to the
# working directory, so running from /app/data puts the SQLite file (and its
# WAL/SHM sidecars) on the bind-mounted volume without touching bot logic.
WORKDIR /app/data

CMD ["python", "/app/bot.py"]
