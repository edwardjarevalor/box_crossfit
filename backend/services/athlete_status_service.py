from datetime import date, datetime

from backend.app.extensions import db
from backend.models.athletes import Athlete
from backend.models.memberships import Membership, membership_members
from backend.models.status_memberships import StatusMembership
from backend.models.status_athletes import StatusAthlete

# Dias de gracia despues de la fecha de corte antes de suspender por falta de pago.
GRACE_DAYS = 5

# Aproximacion de "3 meses" sin pagar para pasar de Suspendido a Inactivo.
INACTIVE_DAYS = 90

# Estatus manual que el admin asigna a discrecion; la recalculacion automatica no lo sobrescribe.
COURTESY_STATUS_NAME = "Cortesía"


def _as_date(value):
    if isinstance(value, datetime):
        return value.date()
    return value


def _status_id_by_name(name):
    status = StatusAthlete.query.filter(
        db.func.lower(StatusAthlete.description_status_athlete) == name.lower()
    ).first()
    return status.id_status_athlete if status else None


def determine_status_name(id_athlete, today=None):
    today = today or date.today()
    rows = (
        db.session.query(Membership, StatusMembership)
        .join(StatusMembership, Membership.id_status == StatusMembership.id_status_membership)
        .outerjoin(membership_members, membership_members.c.id_membership == Membership.id_membership)
        .filter(
            db.or_(Membership.id_athlete == id_athlete, membership_members.c.id_athlete == id_athlete),
            Membership.start_date <= today,
            Membership.end_date >= today,
        )
        .all()
    )
    status_names = {(status.name or "").strip().lower() for _, status in rows}
    if status_names & {"active", "activo", "activa"}:
        return "Activo"
    if status_names & {"suspended", "suspendido", "suspendida", "pending", "pendiente"}:
        return "Suspendido"
    return "Inactivo"


def recalculate_athlete_status(id_athlete, today=None):
    """Recalcula el estatus a partir de membresías vigentes del atleta."""
    athlete = Athlete.query.get(id_athlete)
    if not athlete:
        return None

    current_status = StatusAthlete.query.get(athlete.id_status) if athlete.id_status else None
    if current_status and current_status.description_status_athlete == COURTESY_STATUS_NAME:
        return athlete

    status_name = determine_status_name(id_athlete, today=today)
    status_id = _status_id_by_name(status_name)
    if not status_id or athlete.id_status == status_id:
        return athlete

    athlete.id_status = status_id
    db.session.commit()
    return athlete


def recalculate_statuses_for_box(id_box=None, today=None):
    """Recalcula el estatus de todos los atletas (opcionalmente filtrados por box).

    Devuelve la cantidad de atletas cuyo estatus cambio.
    """
    query = Athlete.query
    if id_box is not None:
        query = query.filter(Athlete.id_box == id_box)

    updated = 0
    for athlete in query.all():
        previous_status = athlete.id_status
        recalculate_athlete_status(athlete.id_athlete, today=today)
        if athlete.id_status != previous_status:
            updated += 1

    return updated
