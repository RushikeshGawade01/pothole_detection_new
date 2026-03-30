from math import asin, cos, radians, sin, sqrt

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.entities import Contractor, Pothole


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius = 6371.0
    d_lat = radians(lat2 - lat1)
    d_lon = radians(lon2 - lon1)
    a = sin(d_lat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(d_lon / 2) ** 2
    return 2 * radius * asin(sqrt(a))


def calculate_severity(area_ratio: float) -> str:
    if area_ratio < 0.05:
        return "LOW"
    if area_ratio < 0.15:
        return "MEDIUM"
    return "HIGH"


def _open_workload(db: Session, contractor_id: int) -> int:
    return (
        db.query(func.count(Pothole.id))
        .filter(
            Pothole.assigned_contractor_id == contractor_id,
            Pothole.status.in_(["NEW", "IN_PROGRESS"]),
            Pothole.is_pothole.is_(True),
        )
        .scalar()
        or 0
    )


def assign_best_contractor(db: Session, latitude: float, longitude: float, severity: str) -> Contractor | None:
    contractors = db.query(Contractor).filter(Contractor.active.is_(True)).all()
    if not contractors:
        return None

    best = None
    best_score = float("inf")

    for contractor in contractors:
        distance = haversine_km(latitude, longitude, contractor.latitude, contractor.longitude)

        if severity == "HIGH":
            score = distance
        else:
            workload = _open_workload(db, contractor.id)
            score = (distance * 0.7) + (workload * 0.3)

        if score < best_score:
            best_score = score
            best = contractor

    return best
