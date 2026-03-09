from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.auth import create_access_token, hash_password, verify_password
from backend.database import get_db
from backend.models import User
from backend.schemas import TokenResponse, UserLogin, UserRegister

router = APIRouter()


@router.get("/search")
def search_user(username: str, db: Session = Depends(get_db)):
    """사용자 검색 - 없는 사용자 검색 시 에러 발생"""
    user = db.query(User).filter(User.username == username).first()
    # user가 None일 때 .username 접근 시 AttributeError 발생
    return {
        "id": user.id,
        "username": user.username,
        "created_at": str(user.created_at),
        "post_count": len(user.posts),
    }


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(data: UserRegister, db: Session = Depends(get_db)):
    """회원가입"""
    # 중복 사용자 확인
    existing = db.query(User).filter(User.username == data.username).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="이미 존재하는 사용자명입니다",
        )

    # 사용자 생성
    user = User(
        username=data.username,
        password_hash=hash_password(data.password),
    )
    db.add(user)
    db.commit()

    return {"message": "회원가입이 완료되었습니다"}


@router.post("/login", response_model=TokenResponse)
def login(data: UserLogin, db: Session = Depends(get_db)):
    """로그인 → JWT 토큰 발급"""
    user = db.query(User).filter(User.username == data.username).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="사용자명 또는 비밀번호가 올바르지 않습니다",
        )

    access_token = create_access_token(
        data={"sub": str(user.id), "username": user.username}
    )
    return TokenResponse(
        access_token=access_token,
        username=user.username,
    )
