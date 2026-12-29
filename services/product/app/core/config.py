from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "mysql+pymysql://app:apppass@localhost:3306/ecommerce"
    cors_origins: str = "http://localhost:5173"
    aws_region: str = "ap-south-1"
    s3_bucket: str = ""
    image_base_url: str = ""  # CloudFront URL in AWS


settings = Settings()
