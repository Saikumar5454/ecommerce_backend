import uuid

import boto3
from botocore.config import Config

from app.core.config import settings

TYPES = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}


def _client():
    return boto3.client(
        "s3",
        region_name=settings.aws_region,
        endpoint_url=f"https://s3.{settings.aws_region}.amazonaws.com",
        config=Config(signature_version="s3v4"),
    )


def create_upload(content_type: str) -> dict:
    key = f"images/products/{uuid.uuid4().hex}.{TYPES[content_type]}"
    post = _client().generate_presigned_post(
        settings.s3_bucket,
        key,
        Fields={"Content-Type": content_type},
        Conditions=[{"Content-Type": content_type}, ["content-length-range", 1, 5_000_000]],
        ExpiresIn=300,
    )
    return {"key": key, "url": post["url"], "fields": post["fields"]}


def image_url(key: str | None) -> str | None:
    if not key:
        return None
    if settings.image_base_url:
        return f"{settings.image_base_url.rstrip('/')}/{key}"
    if not settings.s3_bucket:
        return None
    return _client().generate_presigned_url(
        "get_object", Params={"Bucket": settings.s3_bucket, "Key": key}, ExpiresIn=3600
    )
