from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


class ProductImageBase(BaseModel):
    url: str = Field(..., max_length=1000)
    sort_order: int = Field(default=0)


class ProductImageCreate(ProductImageBase):
    pass


class ProductImageResponse(ProductImageBase):
    id: int

    model_config = {"from_attributes": True}


class ProductBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=2000)


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=2000)


class ProductResponse(ProductBase):
    id: int
    created_at: str
    updated_at: str
    images: list[ProductImageResponse] = []

    model_config = {"from_attributes": True}
