from backend.app.routes.products import router as products_router
from backend.app.routes.recommendations import router as recommendations_router
from backend.app.routes.projects import router as projects_router
from backend.app.routes.estimators import router as estimators_router
from backend.app.routes.building_care import router as building_care_router
from backend.app.routes.orders import router as orders_router
from backend.app.routes.notifications import router as notifications_router

__all__ = [
    "products_router",
    "recommendations_router",
    "projects_router",
    "estimators_router",
    "building_care_router",
    "orders_router",
    "notifications_router",
]
