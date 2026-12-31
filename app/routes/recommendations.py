from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.models import Product, ProductSpecification, Brand, Category
from backend.app.schemas.schemas import (
    RecommendationRequest,
    RecommendationResponse,
    AIChatRequest,
    AIChatResponse,
    CompareRequest,
    CompareResponse,
    ProductCompareItem
)
from backend.app.services.recommendation_service import RecommendationService
from backend.app.services.ai_service import AIService

router = APIRouter(tags=["AI Advisor & Decision Support"])

COMPARE_DISCLAIMER = (
    "ANXSHOP provides objective comparative parameters based on standard catalog data. "
    "We do not declare an absolute winner, as optimal choice varies based on site conditions, "
    "structural drawings, and engineering specifications. Final selection should be verified with a qualified professional."
)

@router.post("/recommendations", response_model=RecommendationResponse)
def get_recommendations(req: RecommendationRequest, db: Session = Depends(get_db)):
    """
    Transparent rule-based AI recommendation engine.
    Analyzes building type, square footage, soil condition, climate, budget, and construction stage.
    """
    return RecommendationService.get_recommendations(req, db)


@router.post("/ai/chat", response_model=AIChatResponse)
def ai_chat(req: AIChatRequest, db: Session = Depends(get_db)):
    """
    ANXSHOP AI Assistant endpoint.
    Handles What-If exploration, trade-offs, and construction material inquiries.
    """
    return AIService.handle_chat(req, db)


@router.post("/compare", response_model=CompareResponse)
def compare_products(req: CompareRequest, db: Session = Depends(get_db)):
    """
    Side-by-side multi-parameter comparison of up to 3 materials.
    Presents factual parameters (price, spec, delivery, application, sustainability) without declaring a winner.
    """
    if len(req.product_ids) < 2 or len(req.product_ids) > 3:
        raise HTTPException(status_code=400, detail="Comparison requires between 2 and 3 products.")

    products = db.query(Product).filter(Product.id.in_(req.product_ids)).all()
    if len(products) != len(req.product_ids):
        raise HTTPException(status_code=404, detail="One or more selected products could not be found.")

    compare_items: List[ProductCompareItem] = []
    prices = []
    brands = set()

    for p in products:
        spec_text = p.specification.grade_or_spec if p.specification else "Standard Grade"
        app_text = p.specification.application_area if p.specification else "General Construction"
        sustain_text = p.eco_badge if p.is_ecosmart else "Standard Manufacturing Process"

        prices.append(p.price)
        brands.add(p.brand.name if p.brand else "Unknown")

        compare_items.append(ProductCompareItem(
            id=p.id,
            name=p.name,
            brand_name=p.brand.name if p.brand else "Generic",
            category_name=p.category.name if p.category else "Material",
            price=p.price,
            unit=p.unit,
            specification=spec_text,
            application=app_text,
            availability=p.stock_status,
            delivery_speed=p.delivery_speed,
            rating=p.rating,
            sustainability=sustain_text,
            image_url=p.image_url
        ))

    # Generate neutral, objective observations
    observations = []
    if len(prices) >= 2:
        diff = max(prices) - min(prices)
        if diff > 0:
            pct_diff = round((diff / min(prices)) * 100, 1)
            observations.append(f"Price variance across the selected items is approximately {pct_diff}%.")

    if any(p.is_ecosmart for p in products):
        observations.append("One or more options feature an EcoSmart footprint badge with recycled or blended industrial by-products.")

    observations.append("Stock availability and regional warehouse proximity determine final delivery schedules.")

    return CompareResponse(
        products=compare_items,
        neutral_observations=observations,
        disclaimer=COMPARE_DISCLAIMER
    )
