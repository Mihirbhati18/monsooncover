FROM node:24-slim AS site
WORKDIR /site
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend ./
# Empty means "same address as the page": one server hosts the site and the API.
ENV VITE_API_BASE_URL=""
RUN npm run build

FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY backend ./
COPY data /app/data
COPY evidence /app/evidence
COPY --from=site /site/dist /app/frontend/dist
# The app writes only to /app/runtime, which holds the default SQLite database.
RUN useradd --system app && mkdir /app/runtime && chown app /app/runtime
USER app
ENV DATABASE_URL=sqlite:////app/runtime/demo.db FRONTEND_DIST=/app/frontend/dist
EXPOSE 8000
CMD ["sh", "start.sh"]
