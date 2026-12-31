from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.models import Project, ProjectItem, Product
from backend.app.schemas.schemas import (
    ProjectCreate,
    ProjectUpdate,
    ProjectSummaryResponse,
    ProjectItemCreate,
    ProjectItemUpdate,
    ProjectItemResponse
)

router = APIRouter(prefix="/projects", tags=["Project Workspace & Cart"])


def _build_project_summary(proj: Project) -> ProjectSummaryResponse:
    subtotal = sum(item.quantity * item.unit_price for item in proj.items)
    
    # Calculate estimated delivery based on items and quantities
    delivery_charge = 0.0
    if proj.items:
        # Base freight + modest incremental weight charge
        delivery_charge = 450.0 + (len(proj.items) * 50.0)

    total = subtotal + delivery_charge

    return ProjectSummaryResponse(
        id=proj.id,
        user_id=proj.user_id,
        title=proj.title,
        building_type=proj.building_type,
        area_sqft=proj.area_sqft,
        floors=proj.floors,
        budget_level=proj.budget_level,
        estimated_budget=proj.estimated_budget,
        notes=proj.notes,
        status=proj.status,
        created_at=proj.created_at,
        items=proj.items,
        subtotal=round(subtotal, 2),
        estimated_delivery=round(delivery_charge, 2),
        estimated_total=round(total, 2),
        item_count=sum(item.quantity for item in proj.items)
    )


@router.get("", response_model=List[ProjectSummaryResponse])
def get_projects(db: Session = Depends(get_db)):
    """Fetch all projects for the user."""
    projects = db.query(Project).all()
    if not projects:
        # Auto-create a default project if none exists
        default_proj = Project(
            user_id=1,
            title="My Residential Project",
            building_type="Residential House",
            area_sqft=1200.0,
            floors=1,
            budget_level="Mid-Range"
        )
        db.add(default_proj)
        db.commit()
        db.refresh(default_proj)
        projects = [default_proj]

    return [_build_project_summary(p) for p in projects]


@router.get("/active", response_model=ProjectSummaryResponse)
def get_active_project(db: Session = Depends(get_db)):
    """Fetch current active project workspace."""
    proj = db.query(Project).filter(Project.status == "Active").first()
    if not proj:
        proj = db.query(Project).first()
    if not proj:
        proj = Project(
            user_id=1,
            title="My Residential Project",
            building_type="Residential House",
            area_sqft=1200.0,
            floors=1,
            budget_level="Mid-Range",
            status="Active"
        )
        db.add(proj)
        db.commit()
        db.refresh(proj)

    return _build_project_summary(proj)


@router.get("/{id}", response_model=ProjectSummaryResponse)
def get_project(id: int, db: Session = Depends(get_db)):
    """Fetch single project workspace by ID."""
    proj = db.query(Project).filter(Project.id == id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found.")
    return _build_project_summary(proj)


@router.post("", response_model=ProjectSummaryResponse)
def create_project(data: ProjectCreate, db: Session = Depends(get_db)):
    """Create a new project workspace."""
    new_proj = Project(
        user_id=1,
        title=data.title,
        building_type=data.building_type,
        area_sqft=data.area_sqft,
        floors=data.floors,
        budget_level=data.budget_level,
        estimated_budget=data.estimated_budget,
        notes=data.notes,
        status="Active"
    )
    db.add(new_proj)
    db.commit()
    db.refresh(new_proj)
    return _build_project_summary(new_proj)


@router.put("/{id}", response_model=ProjectSummaryResponse)
def update_project(id: int, data: ProjectUpdate, db: Session = Depends(get_db)):
    """Update project profile and parameters."""
    proj = db.query(Project).filter(Project.id == id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found.")

    for field, value in data.dict(exclude_unset=True).items():
        setattr(proj, field, value)

    db.commit()
    db.refresh(proj)
    return _build_project_summary(proj)


@router.delete("/{id}")
def delete_project(id: int, db: Session = Depends(get_db)):
    """Delete a project workspace."""
    proj = db.query(Project).filter(Project.id == id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found.")
    db.delete(proj)
    db.commit()
    return {"message": "Project workspace deleted successfully."}


@router.post("/{id}/items", response_model=ProjectSummaryResponse)
def add_project_item(id: int, item_data: ProjectItemCreate, db: Session = Depends(get_db)):
    """
    Add a material product to the project.
    Validates product stock: out-of-stock items cannot be added.
    """
    proj = db.query(Project).filter(Project.id == id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found.")

    product = db.query(Product).filter(Product.id == item_data.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found.")

    if product.stock_status == "Out of Stock":
        raise HTTPException(
            status_code=400,
            detail=f"'{product.name}' is currently unavailable (Out of Stock). Please use 'Notify Me' instead."
        )

    # Check if product is already in project items
    existing = db.query(ProjectItem).filter(
        ProjectItem.project_id == id,
        ProjectItem.product_id == item_data.product_id
    ).first()

    if existing:
        existing.quantity += item_data.quantity
        if item_data.notes:
            existing.notes = item_data.notes
    else:
        new_item = ProjectItem(
            project_id=id,
            product_id=product.id,
            quantity=item_data.quantity,
            unit_price=product.price,
            notes=item_data.notes
        )
        db.add(new_item)

    db.commit()
    db.refresh(proj)
    return _build_project_summary(proj)


@router.put("/{id}/items/{item_id}", response_model=ProjectSummaryResponse)
def update_project_item(id: int, item_id: int, item_data: ProjectItemUpdate, db: Session = Depends(get_db)):
    """Update quantity for an existing material in the project."""
    item = db.query(ProjectItem).filter(ProjectItem.id == item_id, ProjectItem.project_id == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found in this project.")

    item.quantity = item_data.quantity
    if item_data.notes is not None:
        item.notes = item_data.notes

    db.commit()
    proj = db.query(Project).filter(Project.id == id).first()
    return _build_project_summary(proj)


@router.delete("/{id}/items/{item_id}", response_model=ProjectSummaryResponse)
def remove_project_item(id: int, item_id: int, db: Session = Depends(get_db)):
    """Remove a material from the project workspace."""
    item = db.query(ProjectItem).filter(ProjectItem.id == item_id, ProjectItem.project_id == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found in this project.")

    db.delete(item)
    db.commit()
    proj = db.query(Project).filter(Project.id == id).first()
    return _build_project_summary(proj)
