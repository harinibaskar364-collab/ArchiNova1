from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from backend.app.models.models import Product, Category, Brand
from backend.app.schemas.schemas import AIChatRequest, AIChatResponse, ProductResponse

SAFETY_DISCLAIMER = (
    "ANXSHOP provides preliminary, informational recommendations based on the information provided by the user. "
    "Structural safety, material suitability and final repair/construction decisions must be verified through "
    "appropriate testing, applicable standards and a qualified professional."
)

class AIService:
    @staticmethod
    def handle_chat(req: AIChatRequest, db: Session) -> AIChatResponse:
        user_msg = req.message.lower()
        matched_products: List[ProductResponse] = []
        suggested_actions: List[str] = []

        # Check for What-If Scenarios
        if "reduce" in user_msg and "budget" in user_msg or "lower cost" in user_msg or "cheaper" in user_msg:
            products = db.query(Product).filter(Product.budget_level == "Budget", Product.stock_status != "Out of Stock").limit(3).all()
            matched_products = [ProductResponse.from_orm(p) for p in products]
            reply = (
                "### What-If Analysis: Reducing Project Budget\n\n"
                "If you opt to reduce your material budget, here are the key trade-offs to evaluate:\n\n"
                "- **Cost Savings:** Switching from premium to budget-tier products typically lowers direct procurement costs by **15% to 28%**.\n"
                "- **Strength & Compliance:** Standard budget materials (like IS-standard PPC cement and Fe500 grade TMT) reliably satisfy building codes for residential construction.\n"
                "- **Trade-offs:** You may experience slightly longer initial curing cycles (in PPC vs 53-grade OPC) or more basic surface textures that require additional plastering finish.\n\n"
                "**Selected Value-Optimized Alternatives:**"
            )
            suggested_actions = ["Compare Budget vs Mid-Range Options", "Calculate Cement Quantity for Budget Plan", "Explore EcoSmart Alternatives"]

        elif "fast" in user_msg or "urgent" in user_msg or "delivery" in user_msg and ("speed" in user_msg or "quick" in user_msg):
            products = db.query(Product).filter(Product.delivery_speed.in_(["Express", "Urgent"]), Product.stock_status == "In Stock").limit(3).all()
            matched_products = [ProductResponse.from_orm(p) for p in products]
            reply = (
                "### What-If Analysis: Prioritizing Faster Delivery\n\n"
                "When site work is time-sensitive and requires urgent dispatch:\n\n"
                "- **Availability Factor:** Products tagged with **Express (1-2 days)** or **Urgent (Same-Day/Next-Day)** are pre-allocated at regional logistics hubs.\n"
                "- **Logistics Consideration:** Express dispatch may involve a modest freight charge adjustment depending on aggregate order weight.\n"
                "- **Planning Advice:** Grouping structural items (Cement + Steel + Sand) together allows consolidated truckload dispatch.\n\n"
                "**Materials Currently Ready for Rapid Dispatch:**"
            )
            suggested_actions = ["View Express Delivery Inventory", "Consolidate to Single Truckload", "Check Regional Depot Distance"]

        elif "premium" in user_msg or "luxury" in user_msg or "high end" in user_msg or "best quality" in user_msg:
            products = db.query(Product).filter(Product.budget_level == "Premium", Product.stock_status != "Out of Stock").limit(3).all()
            matched_products = [ProductResponse.from_orm(p) for p in products]
            reply = (
                "### What-If Analysis: Selecting Premium Grade Materials\n\n"
                "Evaluating premium materials involves balancing superior characteristics against investment:\n\n"
                "- **Performance Advantages:** Premium materials typically feature stricter dimensional tolerances, higher corrosion resistance (e.g., Fe550D TMT, crystalline waterproofing), and specialized certifications.\n"
                "- **Life-Cycle Economics:** May lower long-term maintenance costs and provide extended service life in exposed environmental zones.\n"
                "- **Cost Impact:** Premium options typically carry a **25% to 40%** premium over baseline options.\n\n"
                "**Leading High-Specification Selections:**"
            )
            suggested_actions = ["Compare Premium vs Standard Grades", "Check High-Durability Waterproofing", "View Technical Test Certificates"]

        elif "cement" in user_msg:
            products = db.query(Product).join(Category).filter(Category.name.ilike("%cement%")).limit(3).all()
            matched_products = [ProductResponse.from_orm(p) for p in products]
            reply = (
                "### ANXSHOP Material Guidance: Cement Selection\n\n"
                "Selecting the right cement depends on structural requirements and environmental exposure:\n\n"
                "- **OPC 53 Grade:** Offers high early compressive strength; ideal for multi-storey columns, beams, and pre-cast elements requiring quick de-shuttering.\n"
                "- **PPC (Portland Pozzolana Cement):** Produces less heat of hydration, provides higher long-term chemical resistance, and reduces micro-cracking in mass concrete and masonry.\n"
                "- **Storage Note:** Always protect cement bags from moisture and ensure direct site delivery within scheduled usage windows.\n\n"
                "**Available Cement Products for Comparison:**"
            )
            suggested_actions = ["Run Cement Quantity Estimator", "Compare OPC 53 vs PPC", "Check Bulk Bag Pricing"]

        elif "steel" in user_msg or "tmt" in user_msg or "reinforcement" in user_msg:
            products = db.query(Product).join(Category).filter(Category.name.ilike("%steel%")).limit(3).all()
            matched_products = [ProductResponse.from_orm(p) for p in products]
            reply = (
                "### ANXSHOP Material Guidance: TMT Steel & Reinforcement\n\n"
                "Key criteria for rebar specification in modern building projects:\n\n"
                "- **Ductility (D Grade):** Specifications with the 'D' suffix (e.g., Fe500D, Fe550D) offer superior elongation and bendability, critical for seismic performance.\n"
                "- **Corrosion Protection:** For coastal or high-moisture regions, consider epoxy-coated or corrosion-resistant steel grades.\n"
                "- **Weight Verification:** Verify standard weight per meter according to IS 1786 upon batch delivery.\n\n"
                "**Verified TMT Rebar Products:**"
            )
            suggested_actions = ["Compare Fe500D vs Fe550D", "Estimate Steel Tonnage for Built-up Area", "View Mill Test Certificates"]

        elif "crack" in user_msg or "seepage" in user_msg or "leak" in user_msg or "damp" in user_msg or "care" in user_msg:
            products = db.query(Product).join(Category).filter(Category.name.ilike("%waterproofing%")).limit(3).all()
            matched_products = [ProductResponse.from_orm(p) for p in products]
            reply = (
                "### ANXSHOP Building Care Observation\n\n"
                "Addressing moisture ingress and surface distress requires careful symptom classification:\n\n"
                "- **Surface Hairline Cracks (<0.5mm):** Often non-structural thermal or shrinkage movement; treatable with flexible elastomeric sealants.\n"
                "- **Active Water Seepage:** Demands source detection (plumbing joints, external facade cracks, or negative hydrostatic pressure).\n"
                "- **Structural Cracks (>2mm or diagonal):** Require on-site inspection by a licensed structural engineer before applying cosmetic fillers.\n\n"
                "**Preliminary Remedial Materials:**"
            )
            suggested_actions = ["Open Building Care Diagnosis Tool", "Log Building Maintenance History", "Explore Waterproofing Systems"]

        else:
            products = db.query(Product).filter(Product.is_featured == True).limit(3).all()
            matched_products = [ProductResponse.from_orm(p) for p in products]
            reply = (
                "### Welcome to ANXSHOP AI Decision Support\n\n"
                "I am your architectural and construction materials decision-support assistant. "
                "I help you analyze requirements, evaluate material trade-offs, and compare specifications across verified brands.\n\n"
                "**How I can assist your project:**\n"
                "- **Material Recommendations:** Match your building type, soil condition, and climate to suitable grades.\n"
                "- **What-If Exploration:** Understand how reducing budget or expediting delivery alters material options.\n"
                "- **Quantity & Budget Estimation:** Preliminary ranges for cement, steel, masonry, and finishes.\n"
                "- **Building Care Assessment:** Preliminary guidance for cracks, seepage, and repair materials.\n\n"
                "Tell me about your project (e.g. *'I am building a 1200 sq.ft house with a medium budget'*)."
            )
            suggested_actions = ["Explore 1200 sq.ft Material Recommendation", "Run Project Quantity Estimator", "Explore EcoSmart Materials"]

        return AIChatResponse(
            reply=reply,
            suggested_actions=suggested_actions,
            matched_products=matched_products,
            safety_disclaimer=SAFETY_DISCLAIMER
        )
