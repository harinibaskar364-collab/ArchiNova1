from datetime import datetime, timedelta
from typing import List, Dict, Any
from backend.app.schemas.schemas import DeliveryOptionResponse

class DeliveryService:
    @staticmethod
    def get_available_options(has_express_items: bool = True) -> List[DeliveryOptionResponse]:
        options = [
            DeliveryOptionResponse(
                id=1,
                code="standard",
                name="Standard Freight Delivery",
                description="Consolidated heavy carrier transport direct to project site. Includes hydraulic unloader support.",
                base_charge=450.0,
                estimated_days="3–5 Business Days",
                is_available=True
            ),
            DeliveryOptionResponse(
                id=2,
                code="express",
                name="Express Regional Dispatch",
                description="Dedicated flatbed dispatch from nearest regional hub within 48 hours.",
                base_charge=850.0,
                estimated_days="1–2 Business Days",
                is_available=has_express_items
            ),
            DeliveryOptionResponse(
                id=3,
                code="urgent",
                name="Urgent Priority Direct-Ship",
                description="Exclusive priority hot-shot freight vehicle for urgent site milestones.",
                base_charge=1450.0,
                estimated_days="Same-Day / Next-Day AM",
                is_available=has_express_items
            )
        ]
        return options

    @staticmethod
    def generate_tracking_timeline(order_created_at: datetime, current_status: str) -> List[Dict[str, Any]]:
        statuses = ["Confirmed", "Packed", "Dispatched", "Out for Delivery", "Delivered"]
        current_idx = statuses.index(current_status) if current_status in statuses else 0

        timeline = []
        base_time = order_created_at or datetime.utcnow()

        events = [
            ("Order Confirmed", "Demo order logged & material allocation reserved in database.", 0),
            ("Packed & Palletized", "Items inspected, shrink-wrapped, and staged at Regional Fulfillment Depot.", 4),
            ("Dispatched from Depot", "Loaded onto heavy freight transport carrier with GPS consignment tracking.", 18),
            ("Out for Delivery", "Carrier arrived at local logistics hub; dispatched for final site delivery.", 36),
            ("Delivered to Site", "Consignment unloaded and signed off by project site contact.", 48),
        ]

        for i, (title, desc, hour_offset) in enumerate(events):
            event_time = base_time + timedelta(hours=hour_offset)
            is_done = i <= current_idx
            is_current = i == current_idx
            timeline.append({
                "status_code": statuses[i],
                "title": title,
                "description": desc,
                "timestamp": event_time.strftime("%d %b %Y, %I:%M %p"),
                "is_completed": is_done,
                "is_current": is_current
            })

        return timeline
