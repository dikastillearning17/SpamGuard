FROM python:3.11-slim AS builder
COPY app/model_service/requirements.txt /tmp/r.txt
RUN pip install --no-cache-dir --prefix=/install -r /tmp/r.txt

FROM python:3.11-slim
ENV PYTHONUNBUFFERED=1 PYTHONPATH=/app
WORKDIR /app
RUN useradd --create-home --uid 10001 appuser
COPY --from=builder /install /usr/local
COPY app ./app
COPY model ./model
USER 10001
EXPOSE 8002
CMD ["uvicorn","app.model_service.main:app","--host","0.0.0.0","--port","8002"]
