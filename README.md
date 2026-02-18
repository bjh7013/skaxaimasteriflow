# Simple Blog Service

FastAPI + Streamlit + SQLite로 만든 간단한 블로그 서비스입니다.

## 기능

- 회원가입 / 로그인 (JWT 인증)
- 게시글 작성 (로그인 필요)
- 게시글 목록 조회
- 게시글 상세 조회

## 기술 스택

- **Backend:** FastAPI, SQLAlchemy, SQLite
- **Frontend:** Streamlit
- **Auth:** JWT (python-jose), bcrypt (passlib)

## 실행 방법

### 1. 의존성 설치

```bash
pip install -r requirements.txt
```

### 2. 백엔드 서버 실행

```bash
uvicorn backend.main:app --reload --port 8000
```

API 문서: http://localhost:8000/docs

### 3. 프론트엔드 실행 (새 터미널)

```bash
streamlit run frontend/app.py --server.port 8501
```

블로그 접속: http://localhost:8501

## 프로젝트 구조

```
├── backend/
│   ├── main.py          # FastAPI 앱
│   ├── config.py        # 설정
│   ├── database.py      # DB 연결
│   ├── models.py        # ORM 모델
│   ├── schemas.py       # Pydantic 스키마
│   ├── auth.py          # 인증 (JWT + bcrypt)
│   └── routers/
│       ├── auth_router.py   # 회원가입, 로그인
│       └── post_router.py   # 게시글 CRUD
└── frontend/
    └── app.py           # Streamlit UI
```

## API 엔드포인트

| Method | Path | Auth | 설명 |
|--------|------|------|------|
| POST | /api/auth/register | X | 회원가입 |
| POST | /api/auth/login | X | 로그인 |
| GET | /api/posts | X | 게시글 목록 |
| GET | /api/posts/{id} | X | 게시글 상세 |
| POST | /api/posts | O | 게시글 작성 |
