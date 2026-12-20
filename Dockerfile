FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m sentinel && mkdir /data && chown sentinel /data
COPY aerial.py detectors.py analyst.py app.py intelligence.py policies.py lab.py vision.py ./
COPY dist/ dist/
ENV ENABLE_VIDEO=0 SENTINEL_DB=/data/sentinel.sqlite
USER sentinel
EXPOSE 8080
CMD ["sh","-c","exec python -m uvicorn app:app --host 0.0.0.0 --port ${PORT:-8080} --workers 1"]
