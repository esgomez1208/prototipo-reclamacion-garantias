from src.domain.models import ValidationResult
from src.domain.enums import CaseStatus
from src.utils.scoring import completeness_score, overall_score

def validate(fields_dict: dict, rules: dict, accuracy_score: float = 1.0) -> ValidationResult:
    required = rules.get("required_fields", [])
    completeness = completeness_score(required, fields_dict)
    score = overall_score(completeness, consistency=1.0, accuracy=accuracy_score)

    approve_threshold = rules["thresholds"]["approve_score"]
    warn_threshold = rules["thresholds"]["warn_score"]

    findings = []
    for k in required:
        if not fields_dict.get(k):
            findings.append(f"Falta campo obligatorio: {k}")

    if score >= approve_threshold:
        return ValidationResult(score=score, passed=True, status=CaseStatus.READY_TO_SUBMIT, findings=findings)
    if score >= warn_threshold:
        return ValidationResult(score=score, passed=False, status=CaseStatus.NEEDS_FIX, findings=findings)
    return ValidationResult(score=score, passed=False, status=CaseStatus.REJECTED, findings=findings)