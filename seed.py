import sys
import os
from datetime import datetime

# Add project root to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.database import engine, Base, SessionLocal
from backend.app.models.models import (
    User,
    Category,
    Brand,
    Product,
    ProductSpecification,
    Inventory,
    Project,
    DeliveryOption,
    Notification
)

def seed_database():
    print("[*] Re-creating database schema...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        print("[*] Seeding Users...")
        demo_user = User(
            name="Harini Baskar",
            email="harini.project@anxshop.demo",
            phone="+91 98401 23456",
            role="client",
            address="Skyline Residences, 4th Avenue, Bangalore, Karnataka"
        )
        db.add(demo_user)
        db.commit()

        print("[*] Seeding 12 Categories...")
        categories_data = [
            {
                "name": "Cement",
                "slug": "cement",
                "description": "High-grade hydraulic cements including OPC 53, OPC 43, and Portland Pozzolana Cement (PPC).",
                "icon_name": "Layers",
                "image_url": "https://images.unsplash.com/photo-1518709268805-4e9042af9f23?auto=format&fit=crop&w=600&q=80",
                "display_order": 1
            },
            {
                "name": "Steel / Reinforcement",
                "slug": "steel-reinforcement",
                "description": "Primary thermo-mechanically treated (TMT) high-yield strength deformed rebar and stirrups.",
                "icon_name": "ShieldAlert",
                "image_url": "https://images.unsplash.com/photo-1504307651254-35680f356dfd?auto=format&fit=crop&w=600&q=80",
                "display_order": 2
            },
            {
                "name": "Sand",
                "slug": "sand",
                "description": "Manufactured M-Sand, Plastering P-Sand, and washed graded river silica sand.",
                "icon_name": "Sparkles",
                "image_url": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=600&q=80",
                "display_order": 3
            },
            {
                "name": "Bricks / Blocks",
                "slug": "bricks-blocks",
                "description": "Lightweight AAC autoclave aerated blocks, fly ash bricks, and high-density red clay bricks.",
                "icon_name": "Box",
                "image_url": "https://images.unsplash.com/photo-1590069261209-f8e9b8642343?auto=format&fit=crop&w=600&q=80",
                "display_order": 4
            },
            {
                "name": "Tiles / Flooring",
                "slug": "tiles-flooring",
                "description": "Glazed vitrified tiles (GVT), full body porcelain, anti-skid bathroom pavers, and granite slabs.",
                "icon_name": "Grid",
                "image_url": "https://images.unsplash.com/photo-1502005229762-ee1b2da94b0d?auto=format&fit=crop&w=600&q=80",
                "display_order": 5
            },
            {
                "name": "Paint",
                "slug": "paint",
                "description": "Architectural interior luxury emulsions, exterior anti-fungal elastomeric weathercoats, and primers.",
                "icon_name": "PaintBucket",
                "image_url": "https://images.unsplash.com/photo-1589939705384-5185137a7f0f?auto=format&fit=crop&w=600&q=80",
                "display_order": 6
            },
            {
                "name": "Waterproofing",
                "slug": "waterproofing",
                "description": "Crystalline damp barriers, elastomeric acrylic coatings, liquid admixtures, and SBS membranes.",
                "icon_name": "Droplets",
                "image_url": "https://images.unsplash.com/photo-1584622650111-993a426fbf0a?auto=format&fit=crop&w=600&q=80",
                "display_order": 7
            },
            {
                "name": "Plumbing",
                "slug": "plumbing",
                "description": "Chlorinated polyvinyl chloride (CPVC), UPVC drainage pipes, brass valves, and concealed cisterns.",
                "icon_name": "Wrench",
                "image_url": "https://images.unsplash.com/photo-1585704032915-c3400ca199e7?auto=format&fit=crop&w=600&q=80",
                "display_order": 8
            },
            {
                "name": "Electrical",
                "slug": "electrical",
                "description": "Flame retardant low smoke (FRLS) copper wires, modular switchboards, MCBs, and heavy PVC conduits.",
                "icon_name": "Zap",
                "image_url": "https://images.unsplash.com/photo-1558346490-a72e53ae2d4f?auto=format&fit=crop&w=600&q=80",
                "display_order": 9
            },
            {
                "name": "Roofing",
                "slug": "roofing",
                "description": "Color-coated galvalume sheets, clay terracotta roof tiles, and polycarbonate skylight panels.",
                "icon_name": "Home",
                "image_url": "https://images.unsplash.com/photo-1513694203232-719a280e022f?auto=format&fit=crop&w=600&q=80",
                "display_order": 10
            },
            {
                "name": "Insulation",
                "slug": "insulation",
                "description": "Thermal rockwool acoustic slabs, extruded polystyrene (XPS), and reflective radiant heat foil barriers.",
                "icon_name": "Flame",
                "image_url": "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=600&q=80",
                "display_order": 11
            },
            {
                "name": "Sustainable Materials",
                "slug": "sustainable-materials",
                "description": "Fly ash geopolymer blocks, recycled plastic composite lumber, low-carbon cement, and solar tiles.",
                "icon_name": "Leaf",
                "image_url": "https://images.unsplash.com/photo-1497435334941-8c899ee9e8e9?auto=format&fit=crop&w=600&q=80",
                "display_order": 12
            }
        ]

        cat_objs = {}
        for c_data in categories_data:
            cat = Category(**c_data)
            db.add(cat)
            db.flush()
            cat_objs[cat.slug] = cat

        print("[*] Seeding Brands...")
        brands_data = [
            {"name": "UltraTech Cement", "slug": "ultratech", "description": "India's largest manufacturer of grey cement and ready-mix concrete.", "rating": 4.9},
            {"name": "Tata Tiscon", "slug": "tata-tiscon", "description": "Pioneering high-ductility Super Ductile (SD) rebar steel technology.", "rating": 4.9},
            {"name": "Jindal Panther", "slug": "jindal-panther", "description": "High-strength Fe 550D TMT rebar with low carbon equivalent.", "rating": 4.8},
            {"name": "ACC Limited", "slug": "acc", "description": "Legacy building materials group specializing in blended and specialized concretes.", "rating": 4.7},
            {"name": "Ambuja Cement", "slug": "ambuja", "description": "Known for micro-fine filler cement with enhanced moisture resistance.", "rating": 4.7},
            {"name": "Asian Paints", "slug": "asian-paints", "description": "Market leader in interior emulsions, exterior primers, and waterproofing chemicals.", "rating": 4.8},
            {"name": "Dr. Fixit", "slug": "dr-fixit", "description": "Specialized waterproofing and construction chemicals from Pidilite.", "rating": 4.8},
            {"name": "Astral Pipes", "slug": "astral", "description": "Engineering-grade CPVC and UPVC plumbing and drainage systems.", "rating": 4.8},
            {"name": "Havells", "slug": "havells", "description": "Certified FRLS electrical cables, switchgears, and distribution boards.", "rating": 4.8},
            {"name": "Supreme Industries", "slug": "supreme", "description": "Advanced piping systems, composite materials, and drainage fittings.", "rating": 4.6},
            {"name": "Saint-Gobain", "slug": "saint-gobain", "description": "World leader in architectural glass, gypsum boards, and acoustic insulation.", "rating": 4.9},
            {"name": "Kajaria Ceramics", "slug": "kajaria", "description": "Premium vitrified floor and wall tiles with digital glaze finishes.", "rating": 4.8},
            {"name": "Berger Paints", "slug": "berger", "description": "Advanced weather-shield architectural coatings and moisture guards.", "rating": 4.6},
            {"name": "Birla A1", "slug": "birla-a1", "description": "Reliable 53-grade high early compressive strength cement.", "rating": 4.5}
        ]

        brand_objs = {}
        for b_data in brands_data:
            brand = Brand(**b_data)
            db.add(brand)
            db.flush()
            brand_objs[brand.slug] = brand

        print("[*] Seeding Catalog Products & Specifications...")
        products_data = [
            # 1. CEMENT
            {
                "name": "UltraTech Super Cement (PPC)",
                "slug": "ultratech-super-ppc",
                "brand_slug": "ultratech",
                "category_slug": "cement",
                "price": 385.0,
                "unit": "50 kg Bag",
                "stock_quantity": 450,
                "stock_status": "In Stock",
                "budget_level": "Mid-Range",
                "delivery_speed": "Express",
                "rating": 4.8,
                "review_count": 89,
                "image_url": "https://images.unsplash.com/photo-1518709268805-4e9042af9f23?auto=format&fit=crop&w=600&q=80",
                "is_featured": True,
                "is_ecosmart": True,
                "eco_badge": "Pozzolana Blended (Lower Clinker Footprint)",
                "spec": {
                    "grade_or_spec": "Portland Pozzolana Cement (PPC) IS 1489",
                    "application_area": "RCC Slabs, Brick Masonry, Wall Plastering, Foundations",
                    "coverage": "Approx. 85–100 sq.ft per bag in 1:4 mortar",
                    "standard_compliance": "IS 1489 (Part 1): 2015",
                    "eco_friendly_details": "Utilizes 30% fly ash pozzolana, reducing embodied carbon by 25%.",
                    "technical_notes": "Optimal for coastal and moderate humidity climates due to lower permeability."
                }
            },
            {
                "name": "UltraTech 53 Grade High-Strength OPC",
                "slug": "ultratech-53-grade-opc",
                "brand_slug": "ultratech",
                "category_slug": "cement",
                "price": 425.0,
                "unit": "50 kg Bag",
                "stock_quantity": 280,
                "stock_status": "In Stock",
                "budget_level": "Premium",
                "delivery_speed": "Standard",
                "rating": 4.9,
                "review_count": 112,
                "image_url": "https://images.unsplash.com/photo-1589939705384-5185137a7f0f?auto=format&fit=crop&w=600&q=80",
                "is_featured": True,
                "is_ecosmart": False,
                "eco_badge": None,
                "spec": {
                    "grade_or_spec": "Ordinary Portland Cement (OPC) 53 Grade",
                    "application_area": "Multi-storey RCC Columns, Pre-stressed Beams, Fast Demolding",
                    "coverage": "High early strength (27 MPa at 3 days, 53+ MPa at 28 days)",
                    "standard_compliance": "IS 12269: 2013",
                    "eco_friendly_details": "Standard clinker formulation with precision grinding.",
                    "technical_notes": "High heat of hydration; strictly adhere to 14-day continuous moist curing."
                }
            },
            {
                "name": "ACC Gold Water Shield Cement",
                "slug": "acc-gold-water-shield",
                "brand_slug": "acc",
                "category_slug": "cement",
                "price": 445.0,
                "unit": "50 kg Bag",
                "stock_quantity": 180,
                "stock_status": "In Stock",
                "budget_level": "Premium",
                "delivery_speed": "Express",
                "rating": 4.8,
                "review_count": 64,
                "image_url": "https://images.unsplash.com/photo-1504307651254-35680f356dfd?auto=format&fit=crop&w=600&q=80",
                "is_featured": False,
                "is_ecosmart": True,
                "eco_badge": "Hydrophobic Water Repellent Formulation",
                "spec": {
                    "grade_or_spec": "Composite Hydrophobic Cement",
                    "application_area": "Basement Retaining Walls, Roof Slabs, Wet Areas, Plinth Beams",
                    "coverage": "Standard mix design M20 to M30 concrete",
                    "standard_compliance": "IS 16415: 2015",
                    "eco_friendly_details": "Engineered with mineral additives that seal micro-pores naturally.",
                    "technical_notes": "Resists water seepage naturally without requiring supplementary liquid admixtures."
                }
            },
            {
                "name": "Ambuja Kawach Premium Cement",
                "slug": "ambuja-kawach-premium",
                "brand_slug": "ambuja",
                "category_slug": "cement",
                "price": 410.0,
                "unit": "50 kg Bag",
                "stock_quantity": 12,
                "stock_status": "Low Stock",
                "budget_level": "Mid-Range",
                "delivery_speed": "Standard",
                "rating": 4.7,
                "review_count": 42,
                "image_url": "https://images.unsplash.com/photo-1518709268805-4e9042af9f23?auto=format&fit=crop&w=600&q=80",
                "is_featured": False,
                "is_ecosmart": True,
                "eco_badge": "Waterproof Matrix Technology",
                "spec": {
                    "grade_or_spec": "Specially Blended Anti-Seepage Cement",
                    "application_area": "Terraces, Sunk Slabs, Exterior Columns, Rain-Exposed Façade",
                    "coverage": "Standard masonry and RCC mix coverage",
                    "standard_compliance": "IS 1489 Part 1",
                    "eco_friendly_details": "Incorporates micro-silica and active pozzolanic matrix.",
                    "technical_notes": "Reduces salt efflorescence and preserves steel reinforcement against rust."
                }
            },
            {
                "name": "Birla A1 Strong Cement (43 Grade)",
                "slug": "birla-a1-strong-43",
                "brand_slug": "birla-a1",
                "category_slug": "cement",
                "price": 360.0,
                "unit": "50 kg Bag",
                "stock_quantity": 0,
                "stock_status": "Out of Stock",
                "budget_level": "Budget",
                "delivery_speed": "Standard",
                "rating": 4.4,
                "review_count": 31,
                "image_url": "https://images.unsplash.com/photo-1589939705384-5185137a7f0f?auto=format&fit=crop&w=600&q=80",
                "is_featured": False,
                "is_ecosmart": False,
                "eco_badge": None,
                "spec": {
                    "grade_or_spec": "Ordinary Portland Cement (OPC) 43 Grade",
                    "application_area": "General Residential Plastering, Plain Cement Concrete (PCC), Compound Walls",
                    "coverage": "Standard PCC 1:4:8 and masonry",
                    "standard_compliance": "IS 8112: 2013",
                    "eco_friendly_details": "Standard manufacturing process.",
                    "technical_notes": "Currently awaiting factory restock. Available for pre-booking notification."
                }
            },

            # 2. STEEL / REINFORCEMENT
            {
                "name": "Tata Tiscon 550D Super Ductile Rebar",
                "slug": "tata-tiscon-550d-sd",
                "brand_slug": "tata-tiscon",
                "category_slug": "steel-reinforcement",
                "price": 68500.0,
                "unit": "Metric Tonne",
                "stock_quantity": 40,
                "stock_status": "In Stock",
                "budget_level": "Premium",
                "delivery_speed": "Express",
                "rating": 4.9,
                "review_count": 142,
                "image_url": "https://images.unsplash.com/photo-1504307651254-35680f356dfd?auto=format&fit=crop&w=600&q=80",
                "is_featured": True,
                "is_ecosmart": False,
                "eco_badge": None,
                "spec": {
                    "grade_or_spec": "Fe 550D TMT Super Ductile (12mm / 16mm)",
                    "application_area": "High-Seismic Foundations, Multi-Storey Columns, Critical Beams",
                    "coverage": "Yield Strength >= 550 N/mm², Minimum Elongation 16%",
                    "standard_compliance": "IS 1786: 2008 Fe 550D",
                    "eco_friendly_details": "GreenPro Certified Low-Carbon Steel Production.",
                    "technical_notes": "Superior energy dissipation during seismic tremors. Strict bend radius testing verified."
                }
            },
            {
                "name": "Jindal Panther Fe 500D TMT Rebar",
                "slug": "jindal-panther-500d",
                "brand_slug": "jindal-panther",
                "category_slug": "steel-reinforcement",
                "price": 63200.0,
                "unit": "Metric Tonne",
                "stock_quantity": 65,
                "stock_status": "In Stock",
                "budget_level": "Mid-Range",
                "delivery_speed": "Express",
                "rating": 4.8,
                "review_count": 97,
                "image_url": "https://images.unsplash.com/photo-1504307651254-35680f356dfd?auto=format&fit=crop&w=600&q=80",
                "is_featured": True,
                "is_ecosmart": True,
                "eco_badge": "High Recycled Scrap Induction Melting",
                "spec": {
                    "grade_or_spec": "Fe 500D TMT Rebar (8mm, 10mm, 12mm)",
                    "application_area": "Residential Slabs, Cantilever Balconies, Footings",
                    "coverage": "Yield Strength >= 500 N/mm², Low Carbon (C < 0.25%)",
                    "standard_compliance": "IS 1786: 2008",
                    "eco_friendly_details": "Energy-efficient blast furnace with micro-alloying.",
                    "technical_notes": "Excellent weldability without pre-heating. High bend and re-bend capability."
                }
            },
            {
                "name": "Standard Fe 500 TMT Commercial Rebar",
                "slug": "standard-500-tmt-commercial",
                "brand_slug": "jindal-panther",
                "category_slug": "steel-reinforcement",
                "price": 58900.0,
                "unit": "Metric Tonne",
                "stock_quantity": 25,
                "stock_status": "In Stock",
                "budget_level": "Budget",
                "delivery_speed": "Standard",
                "rating": 4.5,
                "review_count": 38,
                "image_url": "https://images.unsplash.com/photo-1504307651254-35680f356dfd?auto=format&fit=crop&w=600&q=80",
                "is_featured": False,
                "is_ecosmart": False,
                "eco_badge": None,
                "spec": {
                    "grade_or_spec": "Fe 500 Standard Grade",
                    "application_area": "Single Storey Residential, Boundary Walls, Lintels",
                    "coverage": "Standard Yield 500 N/mm²",
                    "standard_compliance": "IS 1786 Baseline",
                    "eco_friendly_details": "Standard secondary re-rolling process.",
                    "technical_notes": "Cost-effective choice for non-critical residential boundary structures."
                }
            },

            # 3. SAND
            {
                "name": "Precision Graded M-Sand (Concrete Grade)",
                "slug": "precision-m-sand-concrete",
                "brand_slug": "acc",
                "category_slug": "sand",
                "price": 52.0,
                "unit": "Cu.Ft",
                "stock_quantity": 3000,
                "stock_status": "In Stock",
                "budget_level": "Mid-Range",
                "delivery_speed": "Urgent",
                "rating": 4.7,
                "review_count": 83,
                "image_url": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=600&q=80",
                "is_featured": True,
                "is_ecosmart": True,
                "eco_badge": "Zero River Dredging (100% Manufactured)",
                "spec": {
                    "grade_or_spec": "Zone II Graded Manufactured Sand (0–4.75mm)",
                    "application_area": "RCC Concrete Mixes (M20, M25, M30), Column Casting",
                    "coverage": "Cubical grain shape for low void ratio",
                    "standard_compliance": "IS 383: 2016 Zone II",
                    "eco_friendly_details": "100% eco-friendly crushed granite alternative to riverbed mining.",
                    "technical_notes": "Silt content strictly below 5%. Zero organic contamination."
                }
            },
            {
                "name": "Triple-Washed Fine Plastering P-Sand",
                "slug": "triple-washed-plastering-p-sand",
                "brand_slug": "acc",
                "category_slug": "sand",
                "price": 58.0,
                "unit": "Cu.Ft",
                "stock_quantity": 1800,
                "stock_status": "In Stock",
                "budget_level": "Mid-Range",
                "delivery_speed": "Express",
                "rating": 4.8,
                "review_count": 56,
                "image_url": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=600&q=80",
                "is_featured": False,
                "is_ecosmart": True,
                "eco_badge": "Triple Hydrocyclone Washed",
                "spec": {
                    "grade_or_spec": "Zone IV Fine Plastering Sand (<2.36mm)",
                    "application_area": "Internal & External Wall Plastering, Pointing, Tile Bedding",
                    "coverage": "Produces smooth crack-free plaster finish",
                    "standard_compliance": "IS 1542: 1992 (Plaster Sand)",
                    "eco_friendly_details": "Controlled micro-fines reduce cement paste requirements by 8%.",
                    "technical_notes": "Eliminates plaster rebound losses and prevents surface crazing."
                }
            },

            # 4. BRICKS / BLOCKS
            {
                "name": "Ultralight AAC Thermal Blocks (4-inch / 6-inch)",
                "slug": "ultralight-aac-thermal-blocks",
                "brand_slug": "saint-gobain",
                "category_slug": "bricks-blocks",
                "price": 62.0,
                "unit": "Piece",
                "stock_quantity": 2500,
                "stock_status": "In Stock",
                "budget_level": "Mid-Range",
                "delivery_speed": "Express",
                "rating": 4.9,
                "review_count": 105,
                "image_url": "https://images.unsplash.com/photo-1590069261209-f8e9b8642343?auto=format&fit=crop&w=600&q=80",
                "is_featured": True,
                "is_ecosmart": True,
                "eco_badge": "Fly Ash Utilization & High Thermal Insulation",
                "spec": {
                    "grade_or_spec": "Grade 1 Autoclaved Aerated Concrete (600x200x150 mm)",
                    "application_area": "External Envelope Walls, Internal Partitions, High-Rise Framing",
                    "coverage": "1 block = approx. 7 red clay bricks",
                    "standard_compliance": "IS 2185 (Part 3): 1984",
                    "eco_friendly_details": "Reduces structural dead load by 50% and HVAC energy by up to 25%.",
                    "technical_notes": "Use specialized thin-bed polymer adhesive rather than traditional thick mortar."
                }
            },
            {
                "name": "Wire-Cut High Density Red Clay Bricks",
                "slug": "wire-cut-red-clay-bricks",
                "brand_slug": "acc",
                "category_slug": "bricks-blocks",
                "price": 12.5,
                "unit": "Piece",
                "stock_quantity": 8000,
                "stock_status": "In Stock",
                "budget_level": "Budget",
                "delivery_speed": "Standard",
                "rating": 4.5,
                "review_count": 48,
                "image_url": "https://images.unsplash.com/photo-1590069261209-f8e9b8642343?auto=format&fit=crop&w=600&q=80",
                "is_featured": False,
                "is_ecosmart": False,
                "eco_badge": None,
                "spec": {
                    "grade_or_spec": "Class 10 Red Clay Kiln-Fired Bricks",
                    "application_area": "Load Bearing Walls, Exposed Brick Facades, Compound Walls",
                    "coverage": "Compressive strength >= 10 N/mm²",
                    "standard_compliance": "IS 1077: 1992",
                    "eco_friendly_details": "Natural kiln fired clay.",
                    "technical_notes": "Requires 24-hour water immersion soaking before laying to prevent water suction from mortar."
                }
            },

            # 5. TILES / FLOORING
            {
                "name": "Kajaria Eterno Glazed Vitrified Tiles (GVT)",
                "slug": "kajaria-eterno-gvt",
                "brand_slug": "kajaria",
                "category_slug": "tiles-flooring",
                "price": 78.0,
                "unit": "Sq.Ft",
                "stock_quantity": 3500,
                "stock_status": "In Stock",
                "budget_level": "Premium",
                "delivery_speed": "Express",
                "rating": 4.8,
                "review_count": 92,
                "image_url": "https://images.unsplash.com/photo-1502005229762-ee1b2da94b0d?auto=format&fit=crop&w=600&q=80",
                "is_featured": True,
                "is_ecosmart": True,
                "eco_badge": "Zero Lead & Heavy Metal Glazes",
                "spec": {
                    "grade_or_spec": "600x1200 mm High-Gloss Marble Polish GVT",
                    "application_area": "Living Rooms, Bedrooms, Commercial Foyers, Dining Halls",
                    "coverage": "Water Absorption < 0.05%, MOHS Hardness 6+",
                    "standard_compliance": "IS 15622: 2017 (Group B Ia)",
                    "eco_friendly_details": "Closed-loop water recycling during hydraulic pressing.",
                    "technical_notes": "Requires 2mm tile spacers and epoxy grout for seamless architectural joints."
                }
            },
            {
                "name": "Kajaria Anti-Skid Matte Floor Tiles",
                "slug": "kajaria-anti-skid-matte",
                "brand_slug": "kajaria",
                "category_slug": "tiles-flooring",
                "price": 48.0,
                "unit": "Sq.Ft",
                "stock_quantity": 2200,
                "stock_status": "In Stock",
                "budget_level": "Budget",
                "delivery_speed": "Standard",
                "rating": 4.6,
                "review_count": 67,
                "image_url": "https://images.unsplash.com/photo-1502005229762-ee1b2da94b0d?auto=format&fit=crop&w=600&q=80",
                "is_featured": False,
                "is_ecosmart": False,
                "eco_badge": None,
                "spec": {
                    "grade_or_spec": "300x300 mm Ceramic Anti-Slip R10 Rating",
                    "application_area": "Bathrooms, Kitchens, Balconies, Utility Areas",
                    "coverage": "High friction coefficient in wet conditions",
                    "standard_compliance": "IS 13753: 1993",
                    "eco_friendly_details": "Energy-efficient roller hearth kiln firing.",
                    "technical_notes": "Textured micro-grip surface prevents slip accidents in wet zones."
                }
            },

            # 6. PAINT
            {
                "name": "Asian Paints Apex Ultima Protek Exterior",
                "slug": "asian-paints-apex-ultima-protek",
                "brand_slug": "asian-paints",
                "category_slug": "paint",
                "price": 540.0,
                "unit": "Liter",
                "stock_quantity": 420,
                "stock_status": "In Stock",
                "budget_level": "Premium",
                "delivery_speed": "Express",
                "rating": 4.9,
                "review_count": 134,
                "image_url": "https://images.unsplash.com/photo-1589939705384-5185137a7f0f?auto=format&fit=crop&w=600&q=80",
                "is_featured": True,
                "is_ecosmart": True,
                "eco_badge": "Zero VOC & Anti-Carbonation Barrier",
                "spec": {
                    "grade_or_spec": "Nanotechnology Elastomeric Exterior Acrylic Coating",
                    "application_area": "Exterior Weather Façades, Parapet Walls, Marine Coastal Exteriors",
                    "coverage": "55–65 sq.ft / Liter (2 Coats)",
                    "standard_compliance": "IS 15489: 2004",
                    "eco_friendly_details": "Zero heavy metal formulation, Ultra-low VOC (< 5 g/L).",
                    "technical_notes": "Bridges cracks up to 2mm. Provides 10-year durability performance warranty."
                }
            },
            {
                "name": "Berger WeatherCoat All Guard",
                "slug": "berger-weathercoat-all-guard",
                "brand_slug": "berger",
                "category_slug": "paint",
                "price": 380.0,
                "unit": "Liter",
                "stock_quantity": 310,
                "stock_status": "In Stock",
                "budget_level": "Mid-Range",
                "delivery_speed": "Standard",
                "rating": 4.6,
                "review_count": 78,
                "image_url": "https://images.unsplash.com/photo-1589939705384-5185137a7f0f?auto=format&fit=crop&w=600&q=80",
                "is_featured": False,
                "is_ecosmart": False,
                "eco_badge": None,
                "spec": {
                    "grade_or_spec": "100% Pure Acrylic Emulsion with Silicon Additives",
                    "application_area": "Exterior Plastered Masonry, Concrete Surfaces",
                    "coverage": "50–60 sq.ft / Liter (2 Coats)",
                    "standard_compliance": "IS 15489 Standard",
                    "eco_friendly_details": "Water-thinnable eco formula.",
                    "technical_notes": "Advanced bio-pack protection prevents unsightly black algae and fungus growth."
                }
            },

            # 7. WATERPROOFING
            {
                "name": "Dr. Fixit Raincoat Neo Elastomeric Coating",
                "slug": "dr-fixit-raincoat-neo",
                "brand_slug": "dr-fixit",
                "category_slug": "waterproofing",
                "price": 485.0,
                "unit": "Liter",
                "stock_quantity": 290,
                "stock_status": "In Stock",
                "budget_level": "Premium",
                "delivery_speed": "Express",
                "rating": 4.9,
                "review_count": 115,
                "image_url": "https://images.unsplash.com/photo-1584622650111-993a426fbf0a?auto=format&fit=crop&w=600&q=80",
                "is_featured": True,
                "is_ecosmart": True,
                "eco_badge": "High Solar Reflectance Index (SRI 105)",
                "spec": {
                    "grade_or_spec": "UV-Resistant High-Build Elastomeric Waterproof Membrane",
                    "application_area": "Terrace Roofs, Parapets, External Walls, Sunken Slabs",
                    "coverage": "30–35 sq.ft / Liter for complete 110-micron film",
                    "standard_compliance": "ASTM D412, ASTM D6083",
                    "eco_friendly_details": "Solar reflective technology drops interior rooftop temperature by 4–6°C.",
                    "technical_notes": "Elongation exceeding 300% handles building thermal expansion seamlessly."
                }
            },
            {
                "name": "Dr. Fixit Pidiproof LW+ Integral Admixture",
                "slug": "dr-fixit-pidiproof-lw-plus",
                "brand_slug": "dr-fixit",
                "category_slug": "waterproofing",
                "price": 165.0,
                "unit": "Liter",
                "stock_quantity": 550,
                "stock_status": "In Stock",
                "budget_level": "Budget",
                "delivery_speed": "Urgent",
                "rating": 4.8,
                "review_count": 160,
                "image_url": "https://images.unsplash.com/photo-1584622650111-993a426fbf0a?auto=format&fit=crop&w=600&q=80",
                "is_featured": False,
                "is_ecosmart": False,
                "eco_badge": None,
                "spec": {
                    "grade_or_spec": "Liquid Integral Waterproofing Compound",
                    "application_area": "Site-mixed Concrete, Foundations, Brick Mortar, External Plastering",
                    "coverage": "Dosing: 200 ml per 50 kg bag of cement",
                    "standard_compliance": "IS 2645: 2003",
                    "eco_friendly_details": "Chloride-free plasticizing formulation.",
                    "technical_notes": "Increases concrete workability while reducing water-cement ratio and permeability."
                }
            },

            # 8. PLUMBING
            {
                "name": "Astral CPVC Pro High-Pressure Pipe & Fittings",
                "slug": "astral-cpvc-pro-pressure",
                "brand_slug": "astral",
                "category_slug": "plumbing",
                "price": 285.0,
                "unit": "3 Meter Length",
                "stock_quantity": 600,
                "stock_status": "In Stock",
                "budget_level": "Premium",
                "delivery_speed": "Express",
                "rating": 4.9,
                "review_count": 88,
                "image_url": "https://images.unsplash.com/photo-1585704032915-c3400ca199e7?auto=format&fit=crop&w=600&q=80",
                "is_featured": True,
                "is_ecosmart": True,
                "eco_badge": "Lead-Free NSF/ANSI 61 Certified",
                "spec": {
                    "grade_or_spec": "CPVC SDR-11 / Class 1 (Hot & Cold Water Rated up to 93°C)",
                    "application_area": "Concealed Bathroom Lines, Solar Water Heater Feeds, Geyser Outlets",
                    "coverage": "Working pressure 28.1 kg/cm² at 23°C",
                    "standard_compliance": "IS 15778: 2007 & ASTM D2846",
                    "eco_friendly_details": "100% recyclable virgin compound with zero heavy metal leaching.",
                    "technical_notes": "Immune to scale buildup, internal galvanic pitting, and chlorine degradation."
                }
            },
            {
                "name": "Supreme UPVC Eco-Drainage Pipe (SWR)",
                "slug": "supreme-upvc-eco-drainage",
                "brand_slug": "supreme",
                "category_slug": "plumbing",
                "price": 420.0,
                "unit": "3 Meter Length",
                "stock_quantity": 380,
                "stock_status": "In Stock",
                "budget_level": "Mid-Range",
                "delivery_speed": "Standard",
                "rating": 4.7,
                "review_count": 52,
                "image_url": "https://images.unsplash.com/photo-1585704032915-c3400ca199e7?auto=format&fit=crop&w=600&q=80",
                "is_featured": False,
                "is_ecosmart": False,
                "eco_badge": None,
                "spec": {
                    "grade_or_spec": "Type B SWR Soil & Rainwater Pipe with Ring-Fit Socket",
                    "application_area": "Soil Waste Stacks, Rainwater Downpipes, Septic Tank Connections",
                    "coverage": "110mm diameter outer dimension",
                    "standard_compliance": "IS 13592: 2013",
                    "eco_friendly_details": "Precision rubber ring jointing eliminates chemical glue runoff.",
                    "technical_notes": "High UV stabilization prevents embrittlement in direct sun exposure."
                }
            },

            # 9. ELECTRICAL
            {
                "name": "Havells LifeLine Plus S3 FRLS Copper Wire",
                "slug": "havells-lifeline-plus-frls",
                "brand_slug": "havells",
                "category_slug": "electrical",
                "price": 2450.0,
                "unit": "90 Meter Coil",
                "stock_quantity": 180,
                "stock_status": "In Stock",
                "budget_level": "Premium",
                "delivery_speed": "Express",
                "rating": 4.9,
                "review_count": 128,
                "image_url": "https://images.unsplash.com/photo-1558346490-a72e53ae2d4f?auto=format&fit=crop&w=600&q=80",
                "is_featured": True,
                "is_ecosmart": True,
                "eco_badge": "100% Electrolytic Bare Copper & RoHS Compliant",
                "spec": {
                    "grade_or_spec": "Flame Retardant Low Smoke (FRLS) 1.5 sq.mm Single Core",
                    "application_area": "Internal Lighting Circuits, False Ceiling Conduits, Bedroom Wiring",
                    "coverage": "Oxygen Index > 29%, Temperature Index > 250°C",
                    "standard_compliance": "IS 694: 2010",
                    "eco_friendly_details": "Halogen-controlled insulation reduces toxic emission during thermal fault.",
                    "technical_notes": "101% IACS copper conductivity lowers electrical line losses and bills."
                }
            },
            {
                "name": "Havells Heavy Duty Power Cable (4 sq.mm)",
                "slug": "havells-heavy-power-cable-4",
                "brand_slug": "havells",
                "category_slug": "electrical",
                "price": 5400.0,
                "unit": "90 Meter Coil",
                "stock_quantity": 90,
                "stock_status": "In Stock",
                "budget_level": "Premium",
                "delivery_speed": "Standard",
                "rating": 4.8,
                "review_count": 61,
                "image_url": "https://images.unsplash.com/photo-1558346490-a72e53ae2d4f?auto=format&fit=crop&w=600&q=80",
                "is_featured": False,
                "is_ecosmart": False,
                "eco_badge": None,
                "spec": {
                    "grade_or_spec": "4.0 sq.mm High Current FRLS Insulated Cable",
                    "application_area": "Air Conditioner Mains, Kitchen Induction, Water Pump Motors",
                    "coverage": "Current carrying capacity up to 29 Amps",
                    "standard_compliance": "IS 694",
                    "eco_friendly_details": "Lead-free PVC sheath.",
                    "technical_notes": "Withstands continuous peak electrical appliance loads without overheating."
                }
            },

            # 10. ROOFING
            {
                "name": "Saint-Gobain Onduline Corrugated Bituminous Roof",
                "slug": "saint-gobain-onduline-roof",
                "brand_slug": "saint-gobain",
                "category_slug": "roofing",
                "price": 850.0,
                "unit": "Sheet (2m x 0.95m)",
                "stock_quantity": 140,
                "stock_status": "In Stock",
                "budget_level": "Mid-Range",
                "delivery_speed": "Standard",
                "rating": 4.7,
                "review_count": 45,
                "image_url": "https://images.unsplash.com/photo-1513694203232-719a280e022f?auto=format&fit=crop&w=600&q=80",
                "is_featured": True,
                "is_ecosmart": True,
                "eco_badge": "50% Recycled Cellulose Fibers (100% Asbestos-Free)",
                "spec": {
                    "grade_or_spec": "Cellulose-Bitumen Organic Corrugated Composite Sheet",
                    "application_area": "Terrace Pergolas, Gazebos, Sloped Villa Roofs, Farmhouses",
                    "coverage": "Effective coverage ~1.6 sq.m per sheet",
                    "standard_compliance": "EN 534 Category R",
                    "eco_friendly_details": "Zero metallic thermal conductivity; does not rust or corrode.",
                    "technical_notes": "Exceptional acoustic dampening: absorbs heavy monsoon rainfall noise."
                }
            },

            # 11. INSULATION
            {
                "name": "Saint-Gobain ISOVER Mineral Rockwool Slab",
                "slug": "saint-gobain-isover-rockwool",
                "brand_slug": "saint-gobain",
                "category_slug": "insulation",
                "price": 145.0,
                "unit": "Sq.Meter",
                "stock_quantity": 210,
                "stock_status": "In Stock",
                "budget_level": "Premium",
                "delivery_speed": "Express",
                "rating": 4.9,
                "review_count": 58,
                "image_url": "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=600&q=80",
                "is_featured": True,
                "is_ecosmart": True,
                "eco_badge": "Volcanic Basalt Rock Fiber (Non-Combustible A1)",
                "spec": {
                    "grade_or_spec": "50mm Thickness, 48 kg/m³ High Density Resin Bonded Slab",
                    "application_area": "Drywall Partitions, Home Theaters, Top Floor Rooftop Ceilings",
                    "coverage": "Thermal Conductivity k = 0.034 W/mK",
                    "standard_compliance": "IS 8183: 1993 & BS 476 Part 4",
                    "eco_friendly_details": "Natural biosoluble mineral stone fibers.",
                    "technical_notes": "Withstands temperatures over 1000°C; acts as a passive fire barrier."
                }
            },

            # 12. SUSTAINABLE MATERIALS
            {
                "name": "EcoSmart Geopolymer High-Strength Green Concrete Block",
                "slug": "ecosmart-geopolymer-green-block",
                "brand_slug": "ultratech",
                "category_slug": "sustainable-materials",
                "price": 72.0,
                "unit": "Block",
                "stock_quantity": 1100,
                "stock_status": "In Stock",
                "budget_level": "Mid-Range",
                "delivery_speed": "Express",
                "rating": 4.9,
                "review_count": 73,
                "image_url": "https://images.unsplash.com/photo-1497435334941-8c899ee9e8e9?auto=format&fit=crop&w=600&q=80",
                "is_featured": True,
                "is_ecosmart": True,
                "eco_badge": "Zero Portland Clinker (70% Lower Carbon Footprint)",
                "spec": {
                    "grade_or_spec": "Alkali-Activated Slag & Fly Ash Geopolymer Matrix",
                    "application_area": "Sustainable Green Building Certified Envelopes, Partition Walls",
                    "coverage": "Compressive Strength >= 12.5 N/mm²",
                    "standard_compliance": "IGBC / GRIHA Compliant Material",
                    "eco_friendly_details": "Cured via ambient geo-polymerization without coal kiln calcination.",
                    "technical_notes": "High acid and sulphate resistance; ideal for industrial and coastal environments."
                }
            },
            {
                "name": "ThermaShield Solar Reflective Roof Tiles",
                "slug": "thermashield-solar-reflective-tiles",
                "brand_slug": "kajaria",
                "category_slug": "sustainable-materials",
                "price": 95.0,
                "unit": "Sq.Ft",
                "stock_quantity": 950,
                "stock_status": "In Stock",
                "budget_level": "Premium",
                "delivery_speed": "Standard",
                "rating": 4.8,
                "review_count": 49,
                "image_url": "https://images.unsplash.com/photo-1497435334941-8c899ee9e8e9?auto=format&fit=crop&w=600&q=80",
                "is_featured": True,
                "is_ecosmart": True,
                "eco_badge": "High Albedo Cool Roof Technology (SRI 108)",
                "spec": {
                    "grade_or_spec": "300x300 mm Zirconium-Infused Ceramic Cool Roof Tiles",
                    "application_area": "Exposed Flat Roof Terraces, Balconies",
                    "coverage": "Reflects >80% of solar radiation back to atmosphere",
                    "standard_compliance": "ASTM E903, ASTM C1371",
                    "eco_friendly_details": "Reduces urban heat island effect and cuts top-floor AC loads by up to 30%.",
                    "technical_notes": "Slip-resistant glazed surface with microscopic light scattering prisms."
                }
            }
        ]

        for p_data in products_data:
            spec_data = p_data.pop("spec")
            brand = brand_objs[p_data.pop("brand_slug")]
            category = cat_objs[p_data.pop("category_slug")]

            product = Product(
                brand_id=brand.id,
                category_id=category.id,
                **p_data
            )
            db.add(product)
            db.flush()

            # Add specification
            spec = ProductSpecification(
                product_id=product.id,
                **spec_data
            )
            db.add(spec)

            # Add inventory record
            inv = Inventory(
                product_id=product.id,
                warehouse_location=f"Central Hub - Sector {product.category_id}",
                quantity_available=product.stock_quantity,
                min_threshold=15
            )
            db.add(inv)

        print("[*] Seeding Delivery Options...")
        delivery_options = [
            DeliveryOption(
                code="standard",
                name="Standard Freight Delivery",
                description="Heavy multi-axle freight carrier transport. Includes site ground unloading support.",
                base_charge=450.0,
                estimated_days="3–5 Business Days",
                is_available=True
            ),
            DeliveryOption(
                code="express",
                name="Express Regional Dispatch",
                description="Direct flatbed dispatch from nearest regional distribution depot within 48 hours.",
                base_charge=850.0,
                estimated_days="1–2 Business Days",
                is_available=True
            ),
            DeliveryOption(
                code="urgent",
                name="Urgent Priority Direct-Ship",
                description="Dedicated hot-shot transport vehicle directly assigned to your delivery address.",
                base_charge=1450.0,
                estimated_days="Same-Day / Next-Day AM",
                is_available=True
            )
        ]
        db.add_all(delivery_options)

        print("[*] Seeding Initial Project...")
        initial_project = Project(
            user_id=1,
            title="Bangalore Villa Construction (G+1)",
            building_type="Residential House",
            area_sqft=1400.0,
            floors=2,
            budget_level="Mid-Range",
            estimated_budget=2500000.0,
            notes="Foundation complete. Preparing for ground floor column casting and brickwork.",
            status="Active"
        )
        db.add(initial_project)

        print("[*] Seeding Smart Alerts & Notifications...")
        notifications = [
            Notification(
                user_id=1,
                title="Professional Verification Reminder",
                message="Before pouring slab concrete, ensure rebar placement, cover blocks, and electrical conduit routing are inspected and signed off by your structural consultant.",
                alert_type="verification"
            ),
            Notification(
                user_id=1,
                title="Stock Notice: Birla A1 43 Grade Cement",
                message="Birla A1 43 Grade Cement is currently out of stock. Alternative recommendation: UltraTech Super PPC (In Stock).",
                alert_type="stock"
            ),
            Notification(
                user_id=1,
                title="Monsoon Water-Resistant Material Advisory",
                message="Seasonal rainfall advisory: consider hydrophobic cement and elastomeric coatings for exposed parapet walls.",
                alert_type="info"
            )
        ]
        db.add_all(notifications)

        db.commit()
        print("[SUCCESS] Database seeding completed successfully with 12 categories, 14 brands, 18 demo products, and sample project data!")

    except Exception as e:
        db.rollback()
        print(f"[ERROR] Database seeding error: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
