# 사내 분실물 센터

오르빗팀(김사과, 오렌지)의 프로젝트. 사내에서 주운 물건을 웹에 등록하고, 주인이 찾아가면 받아 간 사람과 날짜를 기록해서, 직원이 자리에서 맡겨진 물건이 있는지 바로 확인할 수 있게 한다.

## 구현한 기능

| ID | 이름 |
|----|------|
| FEAT-001 | 분실물 목록 보기 (최근 등록 순, 이름 검색, 분류 선택) |
| FEAT-002 | 분실물 등록 (보관 기한 = 등록일 + 30일) |
| FEAT-003 | 주인 찾음 처리 |
| FEAT-004 | 주인 찾음 되돌리기 |

## 기술 스택

- 백엔드: Python, FastAPI
- 화면: React (Vite)
- 데이터베이스: SQLite

## 폴더 구조

```
app/                FastAPI 서버 (main.py, db.py, repository.py, schemas.py, routers/items.py)
frontend/           React 화면 (src/screens: 목록, 등록)
tests/              pytest 테스트
Dockerfile          화면 빌드 + 서버를 한 이미지로 빌드
requirements.txt    Python 패키지
```

## 설치·실행

Docker로 실행:

```bash
docker build -t lost-and-found --build-arg GIT_SHA=local .
docker run --rm -p 8000:8000 -v lost-data:/data lost-and-found
```

Docker 없이 실행:

```bash
pip install -r requirements.txt
cd frontend && npm install && npm run build && cd ..
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

접속 주소: http://localhost:8000

상태 확인: `GET /health`, 버전: `GET /version`

## 테스트

```bash
pip install -r requirements.txt
python -m pytest
```

## 환경변수

| 이름 | 설명 |
|------|------|
| LOST_ITEMS_DB | SQLite 파일 경로 (없으면 ./lost_items.db) |
| FRONTEND_DIST | 빌드된 화면 폴더 (없으면 frontend/dist) |
| GIT_SHA | /version 이 돌려주는 빌드 식별값 (없으면 unknown) |
| PORT | 시작 시 출력하는 접속 주소의 포트 (기본 8000) |
