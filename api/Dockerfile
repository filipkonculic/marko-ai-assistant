FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

RUN addgroup --system marko \
    && adduser --system --ingroup marko --home /app marko

COPY requirements.txt ./
RUN python -m pip install --no-cache-dir \
        --index-url https://download.pytorch.org/whl/cpu \
        "torch<3" \
    && python -m pip install --no-cache-dir --requirement requirements.txt

COPY --chown=marko:marko . .
RUN mkdir -p var/media/documents var/indexes var/models \
    && chown -R marko:marko var \
    && chmod +x docker-entrypoint.sh

USER marko

EXPOSE 8000

ENTRYPOINT ["/app/docker-entrypoint.sh"]
CMD ["gunicorn", "config.wsgi:application", "--bind=0.0.0.0:8000", "--workers=1", "--timeout=180", "--access-logfile=-", "--error-logfile=-"]
