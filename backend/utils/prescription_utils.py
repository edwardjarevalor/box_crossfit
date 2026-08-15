def build_prescription(reps=None, rounds=None, time=None, distance=None, weight=None, fallback=None):
    """Construye un texto legible de prescripción a partir de campos estructurados."""
    parts = []
    if rounds:
        parts.append(f"{rounds} rounds")
    if reps:
        parts.append(f"{reps} reps")
    if time:
        parts.append(str(time))
    if distance:
        parts.append(str(distance))
    if weight:
        parts.append(f"@ {weight}")

    if parts:
        return ", ".join(parts)

    return (fallback or "Sin especificar").strip()
