import os

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./blog.db")

# JWT
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "blog-secret-change-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 480  # 8 hours

# API
API_HOST = os.getenv("API_HOST", "http://localhost:8000")
