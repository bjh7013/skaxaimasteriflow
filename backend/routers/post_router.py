from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.auth import get_current_user
from backend.database import get_db
from backend.models import Post, User
from backend.schemas import PostCreate, PostListResponse, PostResponse

router = APIRouter()


def _post_to_response(post: Post) -> PostResponse:
    """Post ORM 객체를 PostResponse로 변환"""
    return PostResponse(
        id=post.id,
        title=post.title,
        content=post.content,
        author_name=post.author.username,
        created_at=post.created_at,
        updated_at=post.updated_at,
    )


def _post_to_list_response(post: Post) -> PostListResponse:
    """Post ORM 객체를 PostListResponse로 변환"""
    return PostListResponse(
        id=post.id,
        title=post.title,
        author_name=post.author.username,
        created_at=post.created_at,
    )


@router.get("", response_model=List[PostListResponse])
def list_posts(db: Session = Depends(get_db)):
    """게시글 목록 조회 (최신순)"""
    posts = (
        db.query(Post)
        .order_by(Post.created_at.desc())
        .all()
    )
    return [_post_to_list_response(p) for p in posts]


@router.get("/{post_id}", response_model=PostResponse)
def get_post(post_id: int, db: Session = Depends(get_db)):
    """게시글 상세 조회"""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="게시글을 찾을 수 없습니다",
        )
    return _post_to_response(post)


@router.post("", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
def create_post(
    data: PostCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """게시글 작성 (로그인 필요)"""
    post = Post(
        title=data.title,
        content=data.content,
        author_id=current_user.id,
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return _post_to_response(post)
