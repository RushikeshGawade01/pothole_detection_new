from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.models.entities import Contractor, Pothole
from app.schemas.common import (
    AssignmentOverrideRequest,
    ContractorCreate,
    ContractorResponse,
    ContractorUpdate,
    PotholeResponse,
    PotholeStatusUpdateRequest,
)
from app.services.assignment_service import assign_best_contractor, calculate_severity
from app.services.inference_service import run_pothole_detection


router = APIRouter()


@router.post("/upload")
async def upload_image(
    image: UploadFile = File(...),
    latitude: float = Form(...),
    longitude: float = Form(...),
    user_id: int = Form(...),
    db: Session = Depends(get_db),
):
    settings.resolved_upload_dir.mkdir(parents=True, exist_ok=True)
    settings.resolved_output_dir.mkdir(parents=True, exist_ok=True)

    extension = Path(image.filename).suffix or ".jpg"
    file_name = f"{uuid4().hex}{extension}"
    upload_path = settings.resolved_upload_dir / file_name

    with upload_path.open("wb") as buffer:
        buffer.write(await image.read())

    detection = run_pothole_detection(upload_path)

    if not detection["is_pothole"]:
        pothole = Pothole(
            user_id=user_id,
            image_path=str(upload_path),
            latitude=latitude,
            longitude=longitude,
            is_pothole=False,
            confidence=0.0,
            severity="NONE",
            status="REJECTED",
        )
        db.add(pothole)
        db.commit()
        return {
            "status": "NO_POTHOLE",
            "severity": "NONE",
            "assigned_contractor": None,
        }

    severity = calculate_severity(detection["area_ratio"])
    contractor = assign_best_contractor(db, latitude=latitude, longitude=longitude, severity=severity)

    pothole = Pothole(
        user_id=user_id,
        image_path=str(upload_path),
        output_image_path=detection["output_path"],
        latitude=latitude,
        longitude=longitude,
        is_pothole=True,
        confidence=detection["confidence"],
        severity=severity,
        status="NEW",
        assigned_contractor_id=contractor.id if contractor else None,
    )
    db.add(pothole)
    db.commit()

    return {
        "status": "POTHOLE",
        "severity": severity,
        "assigned_contractor": contractor.id if contractor else None,
    }


@router.post("/admin/contractors", response_model=ContractorResponse)
def add_contractor(payload: ContractorCreate, db: Session = Depends(get_db)):
    contractor = Contractor(**payload.model_dump())
    db.add(contractor)
    db.commit()
    db.refresh(contractor)
    return contractor


@router.put("/admin/contractors/{contractor_id}", response_model=ContractorResponse)
def update_contractor(contractor_id: int, payload: ContractorUpdate, db: Session = Depends(get_db)):
    contractor = db.query(Contractor).filter(Contractor.id == contractor_id).first()
    if not contractor:
        raise HTTPException(status_code=404, detail="Contractor not found")

    updates = payload.model_dump(exclude_none=True)
    for key, value in updates.items():
        setattr(contractor, key, value)

    db.commit()
    db.refresh(contractor)
    return contractor


@router.get("/admin/potholes", response_model=list[PotholeResponse])
def get_all_potholes(db: Session = Depends(get_db)):
    return db.query(Pothole).order_by(Pothole.id.desc()).all()


@router.put("/admin/potholes/{pothole_id}/override-assignment", response_model=PotholeResponse)
def override_assignment(pothole_id: int, payload: AssignmentOverrideRequest, db: Session = Depends(get_db)):
    pothole = db.query(Pothole).filter(Pothole.id == pothole_id).first()
    if not pothole:
        raise HTTPException(status_code=404, detail="Pothole not found")

    contractor = db.query(Contractor).filter(Contractor.id == payload.contractor_id).first()
    if not contractor:
        raise HTTPException(status_code=404, detail="Contractor not found")

    pothole.assigned_contractor_id = contractor.id
    db.commit()
    db.refresh(pothole)
    return pothole


@router.get("/contractor/{contractor_id}/potholes", response_model=list[PotholeResponse])
def contractor_potholes(contractor_id: int, db: Session = Depends(get_db)):
    return (
        db.query(Pothole)
        .filter(Pothole.assigned_contractor_id == contractor_id, Pothole.is_pothole.is_(True))
        .order_by(Pothole.id.desc())
        .all()
    )


@router.put("/contractor/potholes/{pothole_id}/status", response_model=PotholeResponse)
def update_pothole_status(pothole_id: int, payload: PotholeStatusUpdateRequest, db: Session = Depends(get_db)):
    pothole = db.query(Pothole).filter(Pothole.id == pothole_id).first()
    if not pothole:
        raise HTTPException(status_code=404, detail="Pothole not found")

    if pothole.assigned_contractor_id != payload.contractor_id:
        raise HTTPException(status_code=403, detail="You are not assigned to this pothole")

    if payload.status not in {"IN_PROGRESS", "COMPLETED"}:
        raise HTTPException(status_code=400, detail="Status must be IN_PROGRESS or COMPLETED")

    pothole.status = payload.status
    db.commit()
    db.refresh(pothole)
    return pothole


@router.get("/users/{user_id}/submissions", response_model=list[PotholeResponse])
def user_submissions(user_id: int, db: Session = Depends(get_db)):
    return db.query(Pothole).filter(Pothole.user_id == user_id).order_by(Pothole.id.desc()).all()
