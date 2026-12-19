FROM python:3.11-slim AS builder
COPY app/frontend/requirements.txt /tmp/r.txt
RUN pip install --no-cache-dir --prefix=/install -r /tmp/r.txt

FROM python:3.11-slim
ENV PYTHONUNBUFFERED=1 PYTHONPATH=/app
WORKDIR /app
RUN useradd --create-home --uid 10001 appuser
COPY --from=builder /install /usr/local
COPY app ./app

USER 10001
EXPOSE 8501
CMD ["streamlit","run","app/frontend/app.py","--server.address","0.0.0.0","--server.port","8501","--server.headless","true"]
