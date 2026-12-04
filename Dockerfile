FROM node:24-slim AS web
WORKDIR /web
COPY web/package.json web/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY web/ ./
RUN npm run build

FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml ./
COPY switch ./switch
RUN pip install --no-cache-dir .
COPY --from=web /web/dist ./web/dist
COPY evals ./evals
COPY medicoes/20261130T081633329158.json ./medicoes/
EXPOSE 8000
CMD ["uvicorn", "switch.api:app", "--host", "0.0.0.0", "--port", "8000"]
