from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.database import init_db
from backend.routers import auth_router, post_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """앱 시작 시 DB 테이블 생성"""
    init_db()
    yield


app = FastAPI(
    title="Simple Blog API",
    description="간단한 블로그 서비스 API",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS 설정 (Streamlit이 다른 포트에서 접근)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우터 등록
app.include_router(auth_router.router, prefix="/api/auth", tags=["Auth"])
app.include_router(post_router.router, prefix="/api/posts", tags=["Posts"])


@app.get("/")
def root():
    return {"message": "Simple Blog API", "docs": "/docs"}
