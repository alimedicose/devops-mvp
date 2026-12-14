# ---- build stage ----
FROM python:3.12-slim AS build
WORKDIR /w
COPY src/requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ---- runtime stage ----
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1
RUN useradd --system --uid 10001 --no-create-home appuser
WORKDIR /app
COPY --from=build /install /usr/local
COPY src/ .
USER 10001
EXPOSE 8000
# 1 worker + threads keeps prometheus_client metrics consistent
CMD ["gunicorn", "-b", "0.0.0.0:8000", "--workers", "1", "--threads", "4", "app:app"]
