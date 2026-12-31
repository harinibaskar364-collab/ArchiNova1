from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from backend.app.models.models import Product, Category, Brand, ProductSpecification
from backend.app.schemas.schemas import RecommendationRequest, RecommendationResponse, RecommendedProductItem, ProductResponse

SAFETY_DISCLAIMER = (
    "ANXSHOP provides preliminary, informational recommendations based on the information provided by the user. "
    "Structural safety, material suitability and final repair/construction decisions must be verified through "
    "appropriate testing, applicable standards and a qualified professional."
)

class RecommendationService:
    @staticmethod
    def get_recommendations(req: RecommendationRequest, db: Session) -> RecommendationResponse:
        # Build structured project understanding
        understanding = {
            "building_profile": f"{req.building_type} ({req.area_sqft:,.0f} sq.ft, {req.floors} {'floor' if req.floors == 1 else 'floors'})",
            "environmental_context": f"Soil: {req.soil_condition} | Climate: {req.climate}",
            "budget_tier": req.budget_level,
            "target_stage": req.construction_stage or "General Structure / RCC",
            "key_consideration": (
                "High corrosion resistance & dense hydration recommended for coastal/moist conditions."
                if "coastal" in req.climate.lower() or "humid" in req.climate.lower() or "rainfall" in req.climate.lower()
                else "High structural stability and standard compressive strength required."
            )
        }

        # Query active products
        query = db.query(Product).join(Category).join(Brand)

        # Filter by material category if specifically requested
        primary_category_name = req.material_category
        if req.material_category:
            query = query.filter(Category.name.ilike(f"%{req.material_category}%"))

        all_products = query.all()

        scored_items = []
        for p in all_products:
            score = 70
            factors = []
            trade_offs = []

            # 1. Budget alignment
            if req.what_if_scenario == "reduce_budget":
                if p.budget_level == "Budget":
                    score += 25
                    factors.append("Optimized for lower overall project expenditure")
                elif p.budget_level == "Mid-Range":
                    score += 10
                    factors.append("Moderate cost with balanced durability")
                else:
                    score -= 15
                    trade_offs.append("Higher upfront purchase cost")
            elif req.what_if_scenario == "premium_materials" or req.budget_level == "Premium":
                if p.budget_level == "Premium":
                    score += 25
                    factors.append("Premium grade specifications and enhanced finishes")
                elif p.budget_level == "Mid-Range":
                    score += 12
                    factors.append("Solid performance profile within acceptable cost bounds")
            else:  # Standard / Mid-Range
                if p.budget_level == req.budget_level:
                    score += 20
                    factors.append(f"Direct match with user selected {req.budget_level} tier")
                elif p.budget_level == "Budget":
                    score += 10
                    factors.append("Economical alternative meeting baseline standards")

            # 2. Environmental & Site condition suitability
            spec_str = f"{p.name} {p.specification.grade_or_spec if p.specification else ''} {p.specification.application_area if p.specification else ''}".lower()
            
            if "coastal" in req.climate.lower() or "rainfall" in req.climate.lower():
                if "ppc" in spec_str or "corrosion" in spec_str or "waterproof" in spec_str or "fe500d" in spec_str:
                    score += 15
                    factors.append("Enhanced resistance to saline atmosphere and moisture permeation")
                elif "53 grade" in spec_str:
                    score += 5
                    trade_offs.append("High heat of hydration requires strict curing in warm conditions")

            if "black cotton" in req.soil_condition.lower() or "settlement" in req.soil_condition.lower():
                if "53 grade" in spec_str or "fe550d" in spec_str or "reinforcement" in spec_str:
                    score += 12
                    factors.append("High tensile strength suitable for soil with expansion potential")

            # 3. Delivery speed preference
            if req.what_if_scenario == "fast_delivery":
                if p.delivery_speed in ["Urgent", "Express"]:
                    score += 20
                    factors.append(f"Fast delivery enabled ({p.delivery_speed} dispatch)")
                else:
                    score -= 10
                    trade_offs.append("Standard transit time (3-5 business days)")
            else:
                if p.delivery_speed in ["Express", "Urgent"]:
                    factors.append(f"Rapid dispatch option available ({p.delivery_speed})")

            # 4. Stock availability check
            if p.stock_status == "In Stock":
                score += 10
                factors.append("Immediately available at regional warehouse")
            elif p.stock_status == "Low Stock":
                score += 5
                factors.append("Limited stock remaining — early allocation recommended")
            else:
                score -= 40
                trade_offs.append("Currently out of stock (requires backorder/re-stocking)")

            # 5. EcoSmart consideration
            if p.is_ecosmart:
                score += 8
                factors.append(f"EcoSmart Feature: {p.eco_badge or 'Lower environmental footprint'}")

            # Normalize why_recommended explanation
            why_text = (
                f"Matches the selected project requirements based on the available product information. "
                f"Selected for {p.category.name if p.category else 'construction'} works in {req.building_type} "
                f"with {p.specification.grade_or_spec if p.specification else 'standard'} engineering grade."
            )

            scored_items.append({
                "product": ProductResponse.from_orm(p),
                "category_name": p.category.name if p.category else "General",
                "why_recommended": why_text,
                "suitability_factors": factors,
                "trade_offs": " | ".join(trade_offs) if trade_offs else "Standard operational handling required.",
                "match_score": min(98, max(50, score))
            })

        # Sort by match score
        scored_items.sort(key=lambda x: x["match_score"], reverse=True)

        primary_recommendations = [RecommendedProductItem(**item) for item in scored_items[:4]]
        alternative_recommendations = [RecommendedProductItem(**item) for item in scored_items[4:8]]

        what_if_insights = None
        if req.what_if_scenario == "reduce_budget":
            what_if_insights = {
                "scenario": "Budget Reduction Focus",
                "trade_off_summary": "Selecting budget-tier options can reduce immediate material expenditure by 15–25%. However, verify that standard compressive strength and curing requirements align with your structural schedule.",
                "recommended_action": "Review budget-tier alternatives with your site supervisor."
            }
        elif req.what_if_scenario == "fast_delivery":
            what_if_insights = {
                "scenario": "Fast Track Delivery Focus",
                "trade_off_summary": "Express and urgent delivery options prioritize in-depot stock with dedicated freight, which may carry a modest freight surcharge.",
                "recommended_action": "Check depot proximity for immediate dispatch dispatching."
            }
        elif req.what_if_scenario == "premium_materials":
            what_if_insights = {
                "scenario": "Premium Specification Focus",
                "trade_off_summary": "Premium grades provide superior finish consistency, enhanced warranty horizons, and advanced standard compliance, with a corresponding 20–35% higher cost per unit.",
                "recommended_action": "Consider premium materials for high-exposure zones like roofing, facade, and wet areas."
            }

        return RecommendationResponse(
            project_understanding=understanding,
            primary_category=primary_category_name or "Multi-Category Material Suite",
            recommended_options=primary_recommendations,
            alternative_options=alternative_recommendations,
            comparable_product_ids=[r.product.id for r in primary_recommendations[:3]],
            what_if_insights=what_if_insights,
            safety_disclaimer=SAFETY_DISCLAIMER
        )
