def completeness_score(required: list[str], extracted: dict) -> float:
    ok = 0
    for key in required:
        if extracted.get(key):
            ok += 1
    return ok / max(len(required), 1)

def overall_score(completeness: float, consistency: float = 1.0, accuracy: float = 1.0) -> float:
    return round(0.5*completeness + 0.3*consistency + 0.2*accuracy, 4) # Promedio ponderado

