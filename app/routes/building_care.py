import json
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.models import BuildingAssessment, MaintenanceHistory, Product, Category
from backend.app.schemas.schemas import (
    BuildingCareRequest,
    BuildingCareResponse,
    MaintenanceHistoryCreate,
    MaintenanceHistoryResponse,
    ProductResponse
)

router = APIRouter(tags=["Building Care AI & Maintenance History"])

CARE_DISCLAIMER = (
    "This is preliminary software guidance. Structural safety and final repair decisions "
    "require appropriate inspection, testing and qualified professional verification."
)

@router.post("/building-care/assessment", response_model=BuildingCareResponse)
def assess_building_care(req: BuildingCareRequest, db: Session = Depends(get_db)):
    """
    AI preliminary diagnostic engine for building care, cracks, and moisture issues.
    Provides observations, inspection checklists, and relevant material categories.
    """
    issue_lower = req.visible_issue.lower()
    area_lower = req.affected_area.lower()

    recommended_cat_names = []
    checks = []

    if "seepage" in issue_lower or "damp" in issue_lower or "leak" in issue_lower:
        observation = (
            f"Preliminary observation indicates active moisture permeation in the {req.affected_area}. "
            f"For a {req.building_age}-year-old structure in a {req.climate_zone} environment, dampness often "
            f"originates from microscopic capillary action, deteriorated exterior flashing, or compromised plumbing joints."
        )
        checks = [
            "Check for concealed pipe pressure drops or leaking plumbing joints inside adjacent wet walls.",
            "Inspect exterior facade for hairline capillary cracks where wind-driven rainwater could enter.",
            "Verify parapet wall plaster condition and terrace corner cove fillets (watertight cant strips).",
            "Examine whether white crystalline powder (efflorescence) is present, signifying chronic salt migration."
        ]
        recommended_cat_names = ["Waterproofing", "Paint"]

    elif "spalling" in issue_lower or "concrete" in issue_lower or "rebar" in issue_lower or "rust" in issue_lower:
        observation = (
            f"Preliminary observation identifies concrete cover detachment (spalling) in the {req.affected_area}. "
            f"This is commonly induced by carbonation or chloride attack causing steel reinforcement to oxidize, "
            f"expand up to 600% in volume, and exert tensile stress exceeding the concrete's tensile limit."
        )
        checks = [
            "Gently tap surrounding concrete with an inspection hammer to detect hollow, delaminated zones.",
            "Measure depth of concrete carbonation using phenolphthalein indicator if testing is conducted.",
            "Do NOT merely conceal with surface mortar without treating exposed rusty rebar with zinc-rich anti-corrosion primer.",
            "CRITICAL: Engage a licensed structural engineer immediately if spalling affects primary load-bearing columns or transfer beams."
        ]
        recommended_cat_names = ["Waterproofing", "Cement", "Steel / Reinforcement"]

    elif "crack" in issue_lower:
        if "beam" in area_lower or "pillar" in area_lower or "foundation" in area_lower:
            observation = (
                f"Preliminary observation identifies distress cracking in primary structural components ({req.affected_area}). "
                f"Cracks in beams, columns, or foundations can indicate shear stress, excessive flexure, or soil movement."
            )
            checks = [
                "Install a glass tell-tale or calibrated acrylic crack-width gauge to measure ongoing movement over 30 days.",
                "Verify whether crack orientation is diagonal (typical 45-degree shear) or vertical (flexural).",
                "Inspect ground perimeter for differential foundation settlement or excessive soil erosion.",
                "Mandatory requirement: Have a structural engineering consultant perform non-destructive ultrasonic pulse velocity or rebound hammer evaluation."
            ]
            recommended_cat_names = ["Cement", "Waterproofing"]
        else:
            observation = (
                f"Preliminary observation suggests non-structural or thermal/shrinkage cracking in {req.affected_area}. "
                f"Commonly observed along masonry-RCC beam junctions due to dissimilar coefficients of thermal expansion."
            )
            checks = [
                "Check whether crack width is under 1.0 mm (standard hairline cosmetic range).",
                "Inspect if crack widens during diurnal temperature shifts (daytime expansion vs nighttime contraction).",
                "Check plaster bonding using light tapping.",
                "Plan for polymer-modified crack filler with flexible fiber-mesh bridging before repainting."
            ]
            recommended_cat_names = ["Waterproofing", "Paint"]

    elif "efflorescence" in issue_lower or "salt" in issue_lower:
        observation = (
            f"Efflorescence represents crystallization of soluble mineral salts deposited on masonry surfaces as water evaporates. "
            f"It confirms recurring water penetration from soil dampness or plumbing leaks."
        )
        checks = [
            "Identify the water source; efflorescence cannot be cured solely by painting over active dampness.",
            "Brush off existing dry salts with a stiff nylon wire brush without soaking with excess water.",
            "Check damp proof course (DPC) integrity at plinth level.",
            "Apply silane-siloxane hydrophobic breathable penetrative sealers once dry."
        ]
        recommended_cat_names = ["Waterproofing", "Paint"]

    else:
        observation = (
            f"Preliminary assessment recorded for {req.visible_issue} in {req.affected_area}. "
            f"Standard periodic building care is advised for structures of age {req.building_age} years."
        )
        checks = [
            "Perform visual inspection every pre-monsoon and post-monsoon cycle.",
            "Verify roof drainage spouts are unobstructed by debris.",
            "Document symptom progression with photos."
        ]
        recommended_cat_names = ["Waterproofing", "Paint", "Cement"]

    # Retrieve relevant products
    products = db.query(Product).join(Category).filter(
        Category.name.in_(recommended_cat_names)
    ).limit(3).all()

    # Save assessment in DB for records
    assessment = BuildingAssessment(
        user_id=1,
        building_age=req.building_age,
        building_type=req.building_type,
        climate_zone=req.climate_zone,
        visible_issue=req.visible_issue,
        affected_area=req.affected_area,
        previous_repairs=req.previous_repairs,
        image_url=req.image_url,
        preliminary_observation=observation,
        what_to_check="\n".join(checks),
        recommended_categories_json=json.dumps(recommended_cat_names),
        disclaimer=CARE_DISCLAIMER
    )
    db.add(assessment)
    db.commit()

    return BuildingCareResponse(
        preliminary_observation=observation,
        what_to_check=checks,
        recommended_categories=recommended_cat_names,
        recommended_product_ids=[p.id for p in products],
        recommended_products=[ProductResponse.from_orm(p) for p in products],
        safety_disclaimer=CARE_DISCLAIMER
    )


@router.get("/building-history", response_model=List[MaintenanceHistoryResponse])
def get_building_history(db: Session = Depends(get_db)):
    """Fetch user's recorded building maintenance and repair history."""
    records = db.query(MaintenanceHistory).order_by(MaintenanceHistory.created_at.desc()).all()
    return records


@router.post("/building-history", response_model=MaintenanceHistoryResponse)
def create_building_history(item: MaintenanceHistoryCreate, db: Session = Depends(get_db)):
    """Log a new building maintenance activity, materials used, and notes to SQLite."""
    record = MaintenanceHistory(
        user_id=1,
        building_age=item.building_age,
        issue_title=item.issue_title,
        issue_description=item.issue_description,
        maintenance_activity=item.maintenance_activity,
        materials_used=item.materials_used,
        maintenance_date=item.maintenance_date,
        technician_or_contractor=item.technician_or_contractor,
        cost=item.cost,
        notes=item.notes
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record
