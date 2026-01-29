from pydantic import BaseModel, Field
from datetime import datetime
from .enums import CaseStatus

class ExtractedFields(BaseModel):
    radicado: str | None = None
    fecha_providencia: str | None = None
    juzgado: str | None = None
    demandante: str | None = None
    demandado: str | None = None
    valor_total: float | None = None

class ValidationResult(BaseModel):
    score: float
    passed: bool    
    status: CaseStatus
    findings: list[str] = Field(default_factory=list)

class Case(BaseModel):
    case_id: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(datetime.timezone.utc))
    customer_id: str | None = None
    obligation_id: str | None = None
    status: CaseStatus = CaseStatus.CREATED
    extracted: ExtractedFields = Field(default_factory=ExtractedFields)
    validation: ValidationResult | None = None