from typing import Dict, Any, List
from fastapi import HTTPException
from backend.app.schemas.schemas import (
    QuantityEstimateRequest,
    QuantityEstimateResponse,
    BudgetEstimateRequest,
    BudgetEstimateResponse,
    CategoryBudgetBreakdown
)

ESTIMATE_DISCLAIMER = (
    "This is a preliminary estimate. Actual quantities depend on drawings, specifications, "
    "site conditions and professional design. This is NOT an engineering-certified calculator."
)

class EstimatorService:
    @staticmethod
    def estimate_quantity(req: QuantityEstimateRequest) -> QuantityEstimateResponse:
        if req.area_sqft <= 0:
            raise HTTPException(status_code=400, detail="Built-up area must be greater than zero.")
        if req.floors < 1:
            raise HTTPException(status_code=400, detail="Number of floors must be at least 1.")

        total_builtup_area = req.area_sqft * req.floors
        cat_lower = req.material_category.lower()

        assumptions = [
            f"Based on total built-up area of {total_builtup_area:,.0f} sq.ft ({req.floors} {'floor' if req.floors == 1 else 'floors'})",
            f"Structure specification: {req.construction_category or 'Standard RCC Frame Structure'}",
            "Includes 5%–8% standard allowance for site wastage, lap lengths, and cutting losses."
        ]

        if "cement" in cat_lower:
            # ~0.40 to 0.45 bags per sq.ft of total builtup area
            min_q = round(total_builtup_area * 0.40)
            max_q = round(total_builtup_area * 0.46)
            unit = "Bags (50 kg)"
            range_str = f"{min_q:,} – {max_q:,} Bags (50 kg)"
            assumptions.append("Covers footings, columns, beams, slab, brick masonry mortar, and dual-coat plaster.")

        elif "steel" in cat_lower or "tmt" in cat_lower or "reinforcement" in cat_lower:
            # ~3.5 to 4.2 kg per sq.ft = 0.0035 to 0.0042 Metric Tonnes per sq.ft
            min_tons = round((total_builtup_area * 3.5) / 1000.0, 2)
            max_tons = round((total_builtup_area * 4.2) / 1000.0, 2)
            unit = "Metric Tonnes"
            range_str = f"{min_tons} – {max_tons} Metric Tonnes"
            assumptions.append("Assumes medium seismic zone (Zone III) residential RCC detailing according to IS 13920.")

        elif "sand" in cat_lower:
            # ~1.6 to 1.9 cu.ft per sq.ft
            min_q = round(total_builtup_area * 1.6)
            max_q = round(total_builtup_area * 1.95)
            unit = "Cubic Feet (Cu.Ft)"
            range_str = f"{min_q:,} – {max_q:,} Cu.Ft (approx. {round(min_q/100, 1)}–{round(max_q/100, 1)} Brass)"
            assumptions.append("Applies to manufactured sand (M-Sand for RCC and P-Sand for plastering).")

        elif "brick" in cat_lower or "block" in cat_lower:
            # Red clay bricks: ~8 - 9.5 bricks/sqft; AAC blocks: ~1.2 - 1.4 blocks/sqft
            min_bricks = round(total_builtup_area * 8.2)
            max_bricks = round(total_builtup_area * 9.6)
            min_aac = round(total_builtup_area * 1.2)
            max_aac = round(total_builtup_area * 1.45)
            unit = "Pieces / Blocks"
            range_str = f"{min_bricks:,} – {max_bricks:,} Standard Bricks (OR {min_aac:,} – {max_aac:,} AAC Blocks)"
            assumptions.append("Based on standard external 9-inch and internal 4.5-inch partition wall layouts.")

        elif "tile" in cat_lower or "flooring" in cat_lower:
            # Built-up area + 15% skirting & cuts
            min_q = round(total_builtup_area * 1.12)
            max_q = round(total_builtup_area * 1.25)
            unit = "Square Feet (Sq.Ft)"
            range_str = f"{min_q:,} – {max_q:,} Sq.Ft"
            assumptions.append("Includes living, bedrooms, kitchen, skirting allowance, and 7% tile breakage margin.")

        elif "paint" in cat_lower:
            # Surface area is ~2.8x floor area for walls & ceilings
            wall_area = total_builtup_area * 2.8
            # Coverage ~55-65 sqft per liter for 2 coats + primer
            min_q = round(wall_area / 65)
            max_q = round(wall_area / 52)
            unit = "Liters"
            range_str = f"{min_q:,} – {max_q:,} Liters"
            assumptions.append("Calculated for 1 coat of masonry primer + 2 coats of emulsion topcoat.")

        elif "waterproof" in cat_lower:
            # Terrace + wet bathrooms ~0.35x built-up area
            wet_area = total_builtup_area * 0.35
            min_kg = round(wet_area * 1.2)
            max_kg = round(wet_area * 1.6)
            unit = "Kilograms / Liters"
            range_str = f"{min_kg:,} – {max_kg:,} Kg/L"
            assumptions.append("Assumes 2 coats of flexible elastomeric liquid waterproofing on terrace and wet sunk slabs.")

        else:
            min_q = round(total_builtup_area * 0.5)
            max_q = round(total_builtup_area * 0.8)
            unit = "Units"
            range_str = f"{min_q:,} – {max_q:,} Units"
            assumptions.append("Estimated based on proportional built-up area footprint.")

        return QuantityEstimateResponse(
            material_category=req.material_category,
            unit=unit,
            min_quantity=float(min_q if "min_q" in locals() else min_tons if "min_tons" in locals() else min_bricks),
            max_quantity=float(max_q if "max_q" in locals() else max_tons if "max_tons" in locals() else max_bricks),
            range_display=range_str,
            assumptions=assumptions,
            disclaimer=ESTIMATE_DISCLAIMER
        )

    @staticmethod
    def estimate_budget(req: BudgetEstimateRequest) -> BudgetEstimateResponse:
        if req.area_sqft <= 0:
            raise HTTPException(status_code=400, detail="Area must be greater than zero.")
        if req.floors < 1:
            raise HTTPException(status_code=400, detail="Floors must be at least 1.")

        total_area = req.area_sqft * req.floors

        # Material rate per sq.ft based on budget tier
        rates = {
            "Budget": 750.0,
            "Mid-Range": 1050.0,
            "Premium": 1550.0
        }
        rate_sqft = rates.get(req.budget_level, 1050.0)

        estimated_material_cost = total_area * rate_sqft

        # Estimated delivery cost (approx 3% to 4.5% of material value for heavy freight)
        delivery_rate = 0.035 if req.budget_level == "Budget" else 0.04
        estimated_delivery_cost = round(estimated_material_cost * delivery_rate)

        estimated_total = estimated_material_cost + estimated_delivery_cost

        # Typical material distribution in building construction
        breakdown_pcts = [
            ("Cement (Structural & Finishing)", 0.22, "PPC / OPC 53 Grade"),
            ("Steel / Reinforcement Rebar", 0.24, "Fe500D / Fe550D TMT"),
            ("Sand & Aggregates (Coarse/Fine)", 0.12, "Graded M-Sand & 20mm Blue Metal"),
            ("Bricks / AAC Blocks", 0.10, "AAC Blocks / Wire-cut Red Bricks"),
            ("Flooring & Wall Tiles", 0.12, "Glazed Vitrified GVT Tiles"),
            ("Paints & Exterior Coatings", 0.07, "Weatherproof Acrylic Emulsion"),
            ("Plumbing & Electrical Rough-in", 0.08, "CPVC SDR-11 & FRLS Copper Cables"),
            ("Waterproofing & Admixtures", 0.05, "Elastomeric Acrylic Polymer")
        ]

        breakdowns = []
        for cat_name, pct, grade in breakdown_pcts:
            breakdowns.append(CategoryBudgetBreakdown(
                category_name=cat_name,
                share_percentage=pct * 100,
                estimated_amount=round(estimated_material_cost * pct),
                suggested_grade=grade
            ))

        budget_progress = None
        if req.target_budget and req.target_budget > 0:
            budget_progress = round((estimated_total / req.target_budget) * 100, 1)

        return BudgetEstimateResponse(
            building_type=req.building_type,
            area_sqft=req.area_sqft,
            floors=req.floors,
            budget_level=req.budget_level,
            estimated_material_cost=estimated_material_cost,
            estimated_delivery_cost=estimated_delivery_cost,
            estimated_project_material_cost=estimated_total,
            rate_per_sqft_material=rate_sqft,
            category_breakdown=breakdowns,
            budget_usage_progress=budget_progress,
            disclaimer=ESTIMATE_DISCLAIMER
        )
