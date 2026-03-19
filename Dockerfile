FROM python:3.12-slim
WORKDIR /app
RUN pip install poetry==1.8.4
COPY pyproject.toml README.md /app/
RUN poetry config virtualenvs.create false && poetry install --no-interaction --no-ansi
COPY . /app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
