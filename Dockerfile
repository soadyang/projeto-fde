FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml ./
COPY switch ./switch
RUN pip install --no-cache-dir .
EXPOSE 8000
CMD ["uvicorn", "switch.api:app", "--host", "0.0.0.0", "--port", "8000"]
