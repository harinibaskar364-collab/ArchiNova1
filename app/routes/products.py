from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_

from backend.app.database import get_db
from backend.app.models.models import Product, Category, Brand, ProductSpecification
from backend.app.schemas.schemas import (
    ProductResponse,
    CategoryResponse,
    BrandResponse
)

router = APIRouter(tags=["Products & Catalog"])


@router.get("/categories", response_model=List[CategoryResponse])
def get_categories(db: Session = Depends(get_db)):
    """Fetch all 12 construction material categories."""
    return db.query(Category).order_by(Category.display_order.asc(), Category.name.asc()).all()


@router.get("/brands", response_model=List[BrandResponse])
def get_brands(db: Session = Depends(get_db)):
    """Fetch verified brands in the catalog."""
    return db.query(Brand).order_by(Brand.rating.desc(), Brand.name.asc()).all()


@router.get("/products", response_model=List[ProductResponse])
def get_products(
    category: Optional[str] = Query(None, description="Category slug or name"),
    brand: Optional[str] = Query(None, description="Brand slug or name"),
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    budget_level: Optional[str] = Query(None, description="Budget, Mid-Range, Premium"),
    delivery_speed: Optional[str] = Query(None, description="Standard, Express, Urgent"),
    stock_status: Optional[str] = Query(None, description="In Stock, Low Stock, Out of Stock"),
    rating: Optional[float] = Query(None, ge=1, le=5),
    is_featured: Optional[bool] = None,
    is_ecosmart: Optional[bool] = None,
    application: Optional[str] = Query(None, description="Filter by application keyword"),
    specification: Optional[str] = Query(None, description="Filter by specification keyword"),
    sort: Optional[str] = Query("featured", description="price_asc, price_desc, rating_desc, name_asc, featured"),
    db: Session = Depends(get_db)
):
    """
    Search and filter products across 9 operational dimensions:
    Category, Brand, Price Range, Budget Level, Specification, Application, Rating, Availability, Delivery Speed.
    """
    query = db.query(Product).join(Category).join(Brand).outerjoin(ProductSpecification)

    if category:
        query = query.filter(
            or_(
                Category.slug == category.lower(),
                Category.name.ilike(f"%{category}%")
            )
        )

    if brand:
        query = query.filter(
            or_(
                Brand.slug == brand.lower(),
                Brand.name.ilike(f"%{brand}%")
            )
        )

    if min_price is not None:
        query = query.filter(Product.price >= min_price)

    if max_price is not None:
        query = query.filter(Product.price <= max_price)

    if budget_level:
        query = query.filter(Product.budget_level.ilike(budget_level))

    if delivery_speed:
        query = query.filter(Product.delivery_speed.ilike(delivery_speed))

    if stock_status:
        query = query.filter(Product.stock_status.ilike(stock_status))

    if rating is not None:
        query = query.filter(Product.rating >= rating)

    if is_featured is not None:
        query = query.filter(Product.is_featured == is_featured)

    if is_ecosmart is not None:
        query = query.filter(Product.is_ecosmart == is_ecosmart)

    if application:
        query = query.filter(ProductSpecification.application_area.ilike(f"%{application}%"))

    if specification:
        query = query.filter(ProductSpecification.grade_or_spec.ilike(f"%{specification}%"))

    # Sorting
    if sort == "price_asc":
        query = query.order_by(Product.price.asc())
    elif sort == "price_desc":
        query = query.order_by(Product.price.desc())
    elif sort == "rating_desc":
        query = query.order_by(Product.rating.desc())
    elif sort == "name_asc":
        query = query.order_by(Product.name.asc())
    else:  # default: featured first, then rating
        query = query.order_by(Product.is_featured.desc(), Product.rating.desc())

    return query.all()


@router.get("/products/{id}", response_model=ProductResponse)
def get_product_by_id(id: int, db: Session = Depends(get_db)):
    """Fetch complete product profile including technical specifications and brand info."""
    product = db.query(Product).filter(Product.id == id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found in ANXSHOP catalog.")
    return product


@router.get("/search", response_model=List[ProductResponse])
def search_products(
    q: Optional[str] = Query(None, description="Search term across name, category, brand, spec"),
    db: Session = Depends(get_db)
):
    """
    Global search across product titles, brand names, categories, specifications, and applications.
    Returns empty list gracefully if no matches found.
    """
    if not q or not q.strip():
        return []

    term = f"%{q.strip()}%"
    results = db.query(Product).join(Category).join(Brand).outerjoin(ProductSpecification).filter(
        or_(
            Product.name.ilike(term),
            Brand.name.ilike(term),
            Category.name.ilike(term),
            ProductSpecification.grade_or_spec.ilike(term),
            ProductSpecification.application_area.ilike(term),
            Product.eco_badge.ilike(term)
        )
    ).order_by(Product.is_featured.desc(), Product.rating.desc()).limit(20).all()

    return results
