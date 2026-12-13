# 1단계: React 화면 빌드
FROM node:20-alpine AS frontend
WORKDIR /frontend
COPY frontend/package.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

# 2단계: FastAPI 서버 + 빌드된 화면
FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY --from=frontend /frontend/dist ./frontend/dist

ARG GIT_SHA=unknown
ENV GIT_SHA=${GIT_SHA} \
    FRONTEND_DIST=/srv/frontend/dist \
    LOST_ITEMS_DB=/data/lost_items.db \
    PYTHONUNBUFFERED=1
RUN mkdir -p /data

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
