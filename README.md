# ecommerce-backend

Local run (from the repo root):

    docker compose up -d mysql
    cd services/product
    # activate venv, then copy .env.example to .env
    alembic upgrade head
    uvicorn app.main:app --reload

API docs: http://localhost:8000/docs
Tests: python -m pytest

Image upload needs S3_BUCKET, AWS credentials (`aws configure`) and this bucket CORS rule:

    [{"AllowedOrigins":["http://localhost:5173"],"AllowedMethods":["POST"],"AllowedHeaders":["*"]}]

Note: there is no login yet, so do not expose the create endpoints publicly.
