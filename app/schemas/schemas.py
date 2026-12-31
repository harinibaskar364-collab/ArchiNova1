from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, EmailStr


# ===================================================
# BRAND & CATEGORY SCHEMAS
# ===================================================

class BrandBase(BaseModel):
    name: str
    slug: str
    logo_url: Optional[str] = None
    description: Optional[str] = None
    rating: float = 4.5
    is_verified: bool = True

class BrandResponse(BrandBase):
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CategoryBase(BaseModel):
    name: str
    slug: str
    description: Optional[str] = None
    icon_name: str = "Package"
    image_url: Optional[str] = None
    display_order: int = 0

class CategoryResponse(CategoryBase):
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ===================================================
# PRODUCT & SPECIFICATION SCHEMAS
# ===================================================

class ProductSpecificationBase(BaseModel):
    grade_or_spec: str
    application_area: str
    coverage: Optional[str] = None
    standard_compliance: Optional[str] = None
    eco_friendly_details: Optional[str] = None
    technical_notes: Optional[str] = None

class ProductSpecificationResponse(ProductSpecificationBase):
    id: int
    product_id: int

    class Config:
        from_attributes = True


class ProductBase(BaseModel):
    name: str
    slug: str
    brand_id: int
    category_id: int
    price: float
    unit: str
    stock_quantity: int = 100
    stock_status: str = "In Stock"  # "In Stock", "Low Stock", "Out of Stock"
    budget_level: str = "Mid-Range"  # "Budget", "Mid-Range", "Premium"
    delivery_speed: str = "Standard"  # "Standard", "Express", "Urgent"
    rating: float = 4.5
    review_count: int = 48
    image_url: Optional[str] = None
    is_featured: bool = False
    is_ecosmart: bool = False
    eco_badge: Optional[str] = None

class ProductResponse(ProductBase):
    id: int
    created_at: Optional[datetime] = None
    brand: Optional[BrandResponse] = None
    category: Optional[CategoryResponse] = None
    specification: Optional[ProductSpecificationResponse] = None

    class Config:
        from_attributes = True


# ===================================================
# PROJECT & CART WORKSPACE SCHEMAS
# ===================================================

class ProjectItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(default=1, ge=1)
    notes: Optional[str] = None

class ProjectItemUpdate(BaseModel):
    quantity: int = Field(..., ge=1)
    notes: Optional[str] = None

class ProjectItemResponse(BaseModel):
    id: int
    project_id: int
    product_id: int
    quantity: int
    unit_price: float
    notes: Optional[str] = None
    created_at: Optional[datetime] = None
    product: Optional[ProductResponse] = None

    class Config:
        from_attributes = True


class ProjectCreate(BaseModel):
    title: str = "My Residential Project"
    building_type: str = "Residential House"
    area_sqft: float = 1200.0
    floors: int = 1
    budget_level: str = "Mid-Range"
    estimated_budget: float = 0.0
    notes: Optional[str] = None

class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    building_type: Optional[str] = None
    area_sqft: Optional[float] = None
    floors: Optional[int] = None
    budget_level: Optional[str] = None
    estimated_budget: Optional[float] = None
    notes: Optional[str] = None
    status: Optional[str] = None

class ProjectSummaryResponse(BaseModel):
    id: int
    user_id: int
    title: str
    building_type: str
    area_sqft: float
    floors: int
    budget_level: str
    estimated_budget: float
    notes: Optional[str] = None
    status: str
    created_at: Optional[datetime] = None
    items: List[ProjectItemResponse] = []
    subtotal: float = 0.0
    estimated_delivery: float = 0.0
    estimated_total: float = 0.0
    item_count: int = 0

    class Config:
        from_attributes = True


# ===================================================
# RECOMMENDATION & AI SCHEMAS
# ===================================================

class RecommendationRequest(BaseModel):
    building_type: str = Field(..., description="e.g. Residential House, Villa, Apartment, Commercial Office")
    area_sqft: float = Field(..., gt=0, description="Gross built-up area in sq.ft")
    floors: int = Field(default=1, ge=1, description="Number of stories/floors")
    soil_condition: Optional[str] = "Normal / Clayey Sand"  # e.g. Black Cotton, Rocky, Sandy, Coastal
    climate: Optional[str] = "Moderate / Tropical"  # e.g. Coastal Humid, Heavy Rainfall, Arid / Hot, Moderate
    budget_level: str = "Mid-Range"  # "Budget", "Mid-Range", "Premium"
    construction_stage: Optional[str] = "Structure / RCC"  # Foundation, Structure, Masonry, Finishing, Waterproofing
    material_category: Optional[str] = None  # Specific category requested (e.g. Cement, Steel)
    application: Optional[str] = None
    what_if_scenario: Optional[str] = None  # e.g. "reduce_budget", "fast_delivery", "premium_materials"

class RecommendedProductItem(BaseModel):
    product: ProductResponse
    category_name: str
    why_recommended: str
    suitability_factors: List[str]
    trade_offs: Optional[str] = None
    match_score: int

class RecommendationResponse(BaseModel):
    project_understanding: Dict[str, Any]
    primary_category: Optional[str] = None
    recommended_options: List[RecommendedProductItem]
    alternative_options: List[RecommendedProductItem] = []
    comparable_product_ids: List[int] = []
    what_if_insights: Optional[Dict[str, Any]] = None
    safety_disclaimer: str


class AIChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str

class AIChatRequest(BaseModel):
    message: str
    context: Optional[Dict[str, Any]] = None
    history: Optional[List[AIChatMessage]] = []

class AIChatResponse(BaseModel):
    reply: str
    suggested_actions: Optional[List[str]] = []
    matched_products: Optional[List[ProductResponse]] = []
    safety_disclaimer: Optional[str] = None


# ===================================================
# ESTIMATION SCHEMAS
# ===================================================

class QuantityEstimateRequest(BaseModel):
    building_type: str
    area_sqft: float = Field(..., gt=0)
    floors: int = Field(default=1, ge=1)
    construction_category: Optional[str] = "RCC Frame Structure"
    material_category: str  # Cement, Steel, Sand, Bricks, Tiles, Paint

class QuantityEstimateResponse(BaseModel):
    material_category: str
    unit: str
    min_quantity: float
    max_quantity: float
    range_display: str
    assumptions: List[str]
    disclaimer: str


class BudgetEstimateRequest(BaseModel):
    building_type: str = "Residential House"
    area_sqft: float = Field(..., gt=0)
    floors: int = Field(default=1, ge=1)
    budget_level: str = "Mid-Range"  # "Budget", "Mid-Range", "Premium"
    target_budget: Optional[float] = None

class CategoryBudgetBreakdown(BaseModel):
    category_name: str
    share_percentage: float
    estimated_amount: float
    suggested_grade: str

class BudgetEstimateResponse(BaseModel):
    building_type: str
    area_sqft: float
    floors: int
    budget_level: str
    estimated_material_cost: float
    estimated_delivery_cost: float
    estimated_project_material_cost: float
    rate_per_sqft_material: float
    category_breakdown: List[CategoryBudgetBreakdown]
    budget_usage_progress: Optional[float] = None
    disclaimer: str


# ===================================================
# BUILDING CARE AI SCHEMAS
# ===================================================

class BuildingCareRequest(BaseModel):
    building_age: int = Field(..., ge=0)
    building_type: str
    climate_zone: str = "Moderate / Humid"
    visible_issue: str
    affected_area: str
    previous_repairs: Optional[str] = None
    image_url: Optional[str] = None

class BuildingCareResponse(BaseModel):
    preliminary_observation: str
    what_to_check: List[str]
    recommended_categories: List[str]
    recommended_product_ids: List[int]
    recommended_products: List[ProductResponse]
    safety_disclaimer: str


class MaintenanceHistoryCreate(BaseModel):
    building_age: int = Field(..., ge=0)
    issue_title: str
    issue_description: Optional[str] = None
    maintenance_activity: str
    materials_used: Optional[str] = None
    maintenance_date: str
    technician_or_contractor: Optional[str] = None
    cost: float = Field(default=0.0, ge=0)
    notes: Optional[str] = None

class MaintenanceHistoryResponse(MaintenanceHistoryCreate):
    id: int
    user_id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ===================================================
# COMPARISON SCHEMAS
# ===================================================

class CompareRequest(BaseModel):
    product_ids: List[int] = Field(..., min_length=2, max_length=3)

class ProductCompareItem(BaseModel):
    id: int
    name: str
    brand_name: str
    category_name: str
    price: float
    unit: str
    specification: str
    application: str
    availability: str
    delivery_speed: str
    rating: float
    sustainability: str
    image_url: Optional[str] = None

class CompareResponse(BaseModel):
    products: List[ProductCompareItem]
    neutral_observations: List[str]
    disclaimer: str


# ===================================================
# DELIVERY SCHEMAS
# ===================================================

class DeliveryOptionResponse(BaseModel):
    id: int
    code: str
    name: str
    description: Optional[str] = None
    base_charge: float
    estimated_days: str
    is_available: bool

    class Config:
        from_attributes = True


# ===================================================
# ORDER & CHECKOUT SCHEMAS
# ===================================================

class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(..., ge=1)

class OrderCreate(BaseModel):
    project_id: Optional[int] = None
    customer_name: str
    customer_email: str
    customer_phone: str
    shipping_address: str
    city: str
    pincode: str
    delivery_method: str = "Standard Freight"
    payment_method: str = "UPI"  # "UPI", "Card", "Net Banking", "Cash on Delivery"
    items: Optional[List[OrderItemCreate]] = None

class OrderItemResponse(BaseModel):
    id: int
    order_id: int
    product_id: int
    product_name: str
    brand_name: str
    price: float
    quantity: int
    unit: str
    total_price: float

    class Config:
        from_attributes = True

class OrderResponse(BaseModel):
    id: int
    order_number: str
    user_id: int
    project_id: Optional[int] = None
    customer_name: str
    customer_email: str
    customer_phone: str
    shipping_address: str
    city: str
    pincode: str
    delivery_method: str
    delivery_charge: float
    subtotal: float
    total_amount: float
    payment_method: str
    payment_status: str
    order_status: str
    tracking_timeline: List[Dict[str, Any]] = []
    created_at: Optional[datetime] = None
    items: List[OrderItemResponse] = []

    class Config:
        from_attributes = True


# ===================================================
# NOTIFICATIONS SCHEMAS
# ===================================================

class NotificationResponse(BaseModel):
    id: int
    user_id: int
    title: str
    message: str
    alert_type: str
    is_read: bool
    link: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
