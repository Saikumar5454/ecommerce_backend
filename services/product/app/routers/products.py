from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.config import settings
from app.crud import product as crud
from app.db.session import get_db
from app.schemas.product import ProductCreate, ProductOut, UploadRequest
from app.services import s3

router = APIRouter(prefix="/api/products", tags=["products"])


def to_out(product) -> ProductOut:
    out = ProductOut.model_validate(product)
    out.image_url = s3.image_url(out.image_key)
    return out


@router.get("", response_model=list[ProductOut])
def list_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return [to_out(p) for p in crud.list_products(db, skip, limit)]


@router.post("/upload-url")
def upload_url(body: UploadRequest):
    if not settings.s3_bucket:
        raise HTTPException(503, "Image upload is not configured")
    if body.content_type not in s3.TYPES:
        raise HTTPException(400, "Use a JPG, PNG or WebP image")
    return s3.create_upload(body.content_type)


@router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = crud.get_product(db, product_id)
    if not product:
        raise HTTPException(404, "Product not found")
    return to_out(product)


@router.post("", response_model=ProductOut, status_code=201)
def create_product(body: ProductCreate, db: Session = Depends(get_db)):
    return to_out(crud.create_product(db, body))
