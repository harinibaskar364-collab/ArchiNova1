from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, Text, DateTime, ForeignKey
)
from sqlalchemy.orm import relationship
from backend.app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, index=True, nullable=False)
    phone = Column(String(20), nullable=True)
    role = Column(String(20), default="client")  # client, engineer, architect
    address = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(80), unique=True, nullable=False)
    slug = Column(String(80), unique=True, index=True, nullable=False)
    description = Column(String(255), nullable=True)
    icon_name = Column(String(50), default="Package")
    image_url = Column(String(255), nullable=True)
    display_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    products = relationship("Product", back_populates="category", cascade="all, delete-orphan")


class Brand(Base):
    __tablename__ = "brands"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(80), unique=True, nullable=False)
    slug = Column(String(80), unique=True, index=True, nullable=False)
    logo_url = Column(String(255), nullable=True)
    description = Column(String(255), nullable=True)
    rating = Column(Float, default=4.5)
    is_verified = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    products = relationship("Product", back_populates="brand")


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    slug = Column(String(150), unique=True, index=True, nullable=False)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    price = Column(Float, nullable=False)
    unit = Column(String(40), nullable=False)
    stock_quantity = Column(Integer, default=100)
    stock_status = Column(String(30), default="In Stock")  # In Stock, Low Stock, Out of Stock
    budget_level = Column(String(20), default="Mid-Range")  # Budget, Mid-Range, Premium
    delivery_speed = Column(String(20), default="Standard")  # Standard, Express, Urgent
    rating = Column(Float, default=4.5)
    review_count = Column(Integer, default=48)
    image_url = Column(String(255), nullable=True)
    is_featured = Column(Boolean, default=False)
    is_ecosmart = Column(Boolean, default=False)
    eco_badge = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    brand = relationship("Brand", back_populates="products")
    category = relationship("Category", back_populates="products")
    specification = relationship("ProductSpecification", back_populates="product", uselist=False, cascade="all, delete-orphan")
    inventory = relationship("Inventory", back_populates="product", uselist=False, cascade="all, delete-orphan")


class ProductSpecification(Base):
    __tablename__ = "product_specifications"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), unique=True, nullable=False)
    grade_or_spec = Column(String(100), nullable=False)
    application_area = Column(String(255), nullable=False)
    coverage = Column(String(100), nullable=True)
    standard_compliance = Column(String(100), nullable=True)
    eco_friendly_details = Column(String(255), nullable=True)
    technical_notes = Column(Text, nullable=True)

    product = relationship("Product", back_populates="specification")


class Inventory(Base):
    __tablename__ = "inventory"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), unique=True, nullable=False)
    warehouse_location = Column(String(100), default="Hub A - Primary Depot")
    quantity_available = Column(Integer, default=100)
    min_threshold = Column(Integer, default=15)
    last_restocked = Column(DateTime, default=datetime.utcnow)

    product = relationship("Product", back_populates="inventory")


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, default=1)
    title = Column(String(150), default="My Residential Project")
    building_type = Column(String(60), default="Residential House")
    area_sqft = Column(Float, default=1200.0)
    floors = Column(Integer, default=1)
    budget_level = Column(String(30), default="Mid-Range")
    estimated_budget = Column(Float, default=0.0)
    notes = Column(Text, nullable=True)
    status = Column(String(30), default="Active")
    created_at = Column(DateTime, default=datetime.utcnow)

    items = relationship("ProjectItem", back_populates="project", cascade="all, delete-orphan")


class ProjectItem(Base):
    __tablename__ = "project_items"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity = Column(Integer, default=1)
    unit_price = Column(Float, nullable=False)
    notes = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="items")
    product = relationship("Product")


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    building_type = Column(String(60), nullable=False)
    area_sqft = Column(Float, nullable=False)
    floors = Column(Integer, default=1)
    soil_condition = Column(String(60), default="Normal / Clayey Sand")
    climate = Column(String(60), default="Moderate / Tropical")
    budget_level = Column(String(30), default="Mid-Range")
    construction_stage = Column(String(60), default="Structure / RCC")
    material_category = Column(String(60), nullable=True)
    application = Column(String(100), nullable=True)
    project_summary = Column(Text, nullable=True)
    recommended_product_ids_json = Column(Text, nullable=True)
    reasoning_json = Column(Text, nullable=True)
    safety_disclaimer = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class BuildingAssessment(Base):
    __tablename__ = "building_assessments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, default=1)
    building_age = Column(Integer, default=5)
    building_type = Column(String(60), nullable=False)
    climate_zone = Column(String(60), default="Moderate / Humid")
    visible_issue = Column(String(120), nullable=False)
    affected_area = Column(String(120), nullable=False)
    previous_repairs = Column(String(255), nullable=True)
    image_url = Column(String(255), nullable=True)
    preliminary_observation = Column(Text, nullable=False)
    what_to_check = Column(Text, nullable=False)
    recommended_categories_json = Column(Text, nullable=False)
    disclaimer = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class MaintenanceHistory(Base):
    __tablename__ = "maintenance_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, default=1)
    building_age = Column(Integer, default=5)
    issue_title = Column(String(150), nullable=False)
    issue_description = Column(Text, nullable=True)
    maintenance_activity = Column(Text, nullable=False)
    materials_used = Column(Text, nullable=True)
    maintenance_date = Column(String(30), nullable=False)
    technician_or_contractor = Column(String(100), nullable=True)
    cost = Column(Float, default=0.0)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class DeliveryOption(Base):
    __tablename__ = "delivery_options"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(30), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(String(255), nullable=True)
    base_charge = Column(Float, default=500.0)
    estimated_days = Column(String(50), default="3-5 Business Days")
    is_available = Column(Boolean, default=True)


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String(40), unique=True, index=True, nullable=False)
    user_id = Column(Integer, default=1)
    project_id = Column(Integer, nullable=True)
    customer_name = Column(String(100), nullable=False)
    customer_email = Column(String(120), nullable=False)
    customer_phone = Column(String(30), nullable=False)
    shipping_address = Column(Text, nullable=False)
    city = Column(String(60), nullable=False)
    pincode = Column(String(20), nullable=False)
    delivery_method = Column(String(60), default="Standard Freight")
    delivery_charge = Column(Float, default=500.0)
    subtotal = Column(Float, default=0.0)
    total_amount = Column(Float, default=0.0)
    payment_method = Column(String(40), default="UPI")
    payment_status = Column(String(40), default="Simulated Paid")
    order_status = Column(String(40), default="Confirmed")  # Confirmed -> Packed -> Dispatched -> Out for Delivery -> Delivered
    tracking_timeline_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    product_id = Column(Integer, nullable=False)
    product_name = Column(String(150), nullable=False)
    brand_name = Column(String(80), nullable=False)
    price = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)
    unit = Column(String(40), nullable=False)
    total_price = Column(Float, nullable=False)

    order = relationship("Order", back_populates="items")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, default=1)
    title = Column(String(120), nullable=False)
    message = Column(Text, nullable=False)
    alert_type = Column(String(30), default="info")  # info, warning, stock, delivery, success, verification
    is_read = Column(Boolean, default=False)
    link = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
