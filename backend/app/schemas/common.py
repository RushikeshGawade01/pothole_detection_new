from pydantic import BaseModel, ConfigDict


class ContractorCreate(BaseModel):
    name: str
    phone: str | None = None
    latitude: float
    longitude: float
    active: bool = True


class ContractorUpdate(BaseModel):
    name: str | None = None
    phone: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    active: bool | None = None


class ContractorResponse(BaseModel):
    id: int
    name: str
    phone: str | None
    latitude: float
    longitude: float
    active: bool

    model_config = ConfigDict(from_attributes=True)


class PotholeResponse(BaseModel):
    id: int
    user_id: int
    image_path: str
    output_image_path: str | None
    latitude: float
    longitude: float
    is_pothole: bool
    confidence: float | None
    severity: str | None
    status: str
    assigned_contractor_id: int | None

    model_config = ConfigDict(from_attributes=True)


class AssignmentOverrideRequest(BaseModel):
    contractor_id: int


class PotholeStatusUpdateRequest(BaseModel):
    contractor_id: int
    status: str
