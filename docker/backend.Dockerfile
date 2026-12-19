FROM python:3.11-slim AS builder
COPY app/backend/requirements.txt /tmp/r.txt
RUN pip install --no-cache-dir --prefix=/install -r /tmp/r.txt

FROM python:3.11-slim
ENV PYTHONUNBUFFERED=1 PYTHONPATH=/app
WORKDIR /app
RUN useradd --create-home --uid 10001 appuser
COPY --from=builder /install /usr/local
COPY app ./app

USER 10001
EXPOSE 8001
CMD ["uvicorn","app.backend.main:app","--host","0.0.0.0","--port","8001"]
