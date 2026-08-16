from backend.app.extensions import db
from backend.models.athletes import Athlete
from backend.models.blood import Blood
from backend.models.box_status import BoxStatus
from backend.models.boxes import Box
from backend.models.block_types import BlockType
from backend.models.coaches import Coach
from backend.models.exercise_categories import ExerciseCategory
from backend.models.exercise_types import ExerciseType
from backend.models.movement_pattern import MovementPattern
from backend.models.notifications_config import NotificationsConfig
from backend.models.progression_levels import ProgressionLevel
from backend.models.pr_types import PrType
from backend.models.roles import Role
from backend.models.status_athletes import StatusAthlete
from backend.models.status_coaches import StatusCoach
from backend.models.status_complementaries import StatusComplementary
from backend.models.status_discounts import StatusDiscount
from backend.models.status_exercises import StatusExercise
from backend.models.status_invoices import StatusInvoice
from backend.models.invoices import Invoice
from backend.models.status_memberships import StatusMembership
from backend.models.memberships import Membership
from backend.models.status_notifications import StatusNotification
from backend.models.status_payments import StatusPayment
from backend.models.status_planning import StatusPlanning
from backend.models.status_reservations import StatusReservation
from backend.models.status_skills import StatusSkill
from backend.models.status_strengths import StatusStrength
from backend.models.status_users import StatusUser
from backend.models.status_warmups import StatusWarmup
from backend.models.status_cooldowns import StatusCooldown
from backend.models.type_notifications import TypeNotification
from backend.models.users import User
from backend.models.wod_types import WodType
from backend.models.weekdays import Weekday
from backend.models.status_classes import StatusClass
from flask import current_app
from werkzeug.security import generate_password_hash


def _first_or_create(model, defaults=None, **filters):
    instance = model.query.filter_by(**filters).first()
    if instance:
        return instance, False

    payload = dict(filters)
    if defaults:
        payload.update(defaults)

    instance = model(**payload)
    db.session.add(instance)
    return instance, True


def _seed_root_user(root_role):
    """Crea o sincroniza el usuario root usando variables de entorno.

    Si el usuario configurado ya existe, actualiza su password/rol.
    Si no existe, reutiliza el primer usuario con rol root o crea uno nuevo.
    """
    password = current_app.config.get("ROOT_BOOTSTRAP_PASSWORD")
    if not password:
        return False

    username = current_app.config.get("ROOT_BOOTSTRAP_USERNAME", "root")
    email = current_app.config.get("ROOT_BOOTSTRAP_EMAIL", "root@boxcrossfit.local")

    root_user = User.query.filter_by(username=username).first()
    if not root_user:
        root_user = User.query.filter_by(id_role=root_role.id_role).order_by(User.id_user.asc()).first()

    if not root_user:
        root_user = User(
            username=username,
            email=email,
            password=generate_password_hash(password),
            id_role=root_role.id_role,
            id_box=None,
        )
        db.session.add(root_user)
        return True

    changed = False
    if root_user.username != username:
        root_user.username = username
        changed = True

    # Solo actualiza email si no choca con otro usuario.
    email_owner = User.query.filter_by(email=email).first()
    if email_owner is None or email_owner.id_user == root_user.id_user:
        if root_user.email != email:
            root_user.email = email
            changed = True

    new_password_hash = generate_password_hash(password)
    if root_user.password != new_password_hash:
        root_user.password = new_password_hash
        changed = True

    if root_user.id_role != root_role.id_role:
        root_user.id_role = root_role.id_role
        changed = True

    if root_user.id_box is not None:
        root_user.id_box = None
        changed = True

    if root_user.is_active is False:
        root_user.is_active = True
        changed = True

    return changed


def _normalize_role_names():
    """Unifica el catalogo de roles a los 4 nombres canonicos: Root, Admin, Coach, Atleta."""
    renames = {"Athlete": "Atleta", "Administrador": "Admin"}
    changed = False

    for old_name, new_name in renames.items():
        old_role = Role.query.filter_by(name=old_name).first()
        if not old_role:
            continue

        target_role = Role.query.filter_by(name=new_name).first()
        if target_role and target_role.id_role != old_role.id_role:
            User.query.filter_by(id_role=old_role.id_role).update({"id_role": target_role.id_role})
            db.session.delete(old_role)
        else:
            old_role.name = new_name
        changed = True

    if changed:
        db.session.commit()


def _normalize_box_status_names():
    """Unifica el catalogo de box_status a los 2 nombres canonicos: Activo, Inactivo."""
    renames = {"Active": "Activo", "Inactive": "Inactivo"}
    changed = False

    for old_name, new_name in renames.items():
        old_status = BoxStatus.query.filter_by(description=old_name).first()
        if not old_status:
            continue

        target_status = BoxStatus.query.filter_by(description=new_name).first()
        if target_status and target_status.id_box_status != old_status.id_box_status:
            Box.query.filter_by(id_status=old_status.id_box_status).update({"id_status": target_status.id_box_status})
            db.session.delete(old_status)
        else:
            old_status.description = new_name
        changed = True

    if changed:
        db.session.commit()


def _normalize_athlete_status_names():
    """Unifica status_athletes a los 4 nombres canonicos: Activo, Suspendido, Inactivo, Cortesía.

    Activo/Suspendido/Inactivo se calculan automaticamente segun solvencia de membresia
    (ver athlete_status_service); Cortesía es un estatus manual (no se recalcula solo).
    Renombra variantes en ingles preexistentes y elimina cualquier otro estatus no canonico
    que no este en uso.
    """
    canonical = ("Activo", "Suspendido", "Inactivo", "Cortesía")
    renames = {"Active": "Activo", "Suspended": "Suspendido", "Inactive": "Inactivo"}
    changed = False

    for old_name, new_name in renames.items():
        old_status = StatusAthlete.query.filter_by(description_status_athlete=old_name).first()
        if not old_status:
            continue

        target_status = StatusAthlete.query.filter_by(description_status_athlete=new_name).first()
        if target_status and target_status.id_status_athlete != old_status.id_status_athlete:
            Athlete.query.filter_by(id_status=old_status.id_status_athlete).update(
                {"id_status": target_status.id_status_athlete}
            )
            db.session.delete(old_status)
        else:
            old_status.description_status_athlete = new_name
        changed = True

    if changed:
        db.session.commit()

    extra_statuses = StatusAthlete.query.filter(
        ~StatusAthlete.description_status_athlete.in_(canonical)
    ).all()
    for status in extra_statuses:
        in_use = Athlete.query.filter_by(id_status=status.id_status_athlete).first()
        if in_use:
            continue
        db.session.delete(status)
        changed = True

    if changed:
        db.session.commit()

    # Fija los IDs canonicos 1=Activo, 2=Suspendido, 3=Inactivo, 4=Cortesía para que sean
    # predecibles (ej. en selects del frontend); solo reubica si el slot destino esta libre.
    desired_ids = {"Activo": 1, "Suspendido": 2, "Inactivo": 3, "Cortesía": 4}
    for name, desired_id in desired_ids.items():
        status = StatusAthlete.query.filter_by(description_status_athlete=name).first()
        if not status or status.id_status_athlete == desired_id:
            continue
        if StatusAthlete.query.get(desired_id) is not None:
            continue

        old_id = status.id_status_athlete
        Athlete.query.filter_by(id_status=old_id).update({"id_status": desired_id})
        status.id_status_athlete = desired_id
        changed = True

    if changed:
        db.session.commit()


def _normalize_coach_status_names():
    """Unifica status_coaches a Activo, Suspendido e Inactivo sin perder asignaciones."""
    renames = {"Active": "Activo", "Suspended": "Suspendido", "Inactive": "Inactivo"}
    changed = False

    for old_name, new_name in renames.items():
        old_status = StatusCoach.query.filter_by(description=old_name).first()
        if not old_status:
            continue

        target_status = StatusCoach.query.filter_by(description=new_name).first()
        if target_status and target_status.id_status_coach != old_status.id_status_coach:
            Coach.query.filter_by(id_status=old_status.id_status_coach).update(
                {"id_status": target_status.id_status_coach}
            )
            db.session.delete(old_status)
        else:
            old_status.description = new_name
        changed = True

    if changed:
        db.session.commit()


def _normalize_reservation_status_names():
    """Unifica los estatus de reserva a Reservada y Cancelada."""
    renames = {"Reserved": "Reservada", "Cancelled": "Cancelada", "Canceled": "Cancelada"}
    changed = False

    for old_name, new_name in renames.items():
        status = StatusReservation.query.filter_by(name=old_name).first()
        if status:
            status.name = new_name
            changed = True

    if changed:
        db.session.commit()


def _normalize_membership_status_names():
    """Unifica los estatus de membresia a Activa, Suspendida y Cancelada."""
    renames = {
        "Active": "Activa",
        "Activo": "Activa",
        "Expired": "Suspendida",
        "Suspended": "Suspendida",
        "Suspendido": "Suspendida",
        "Cancelled": "Cancelada",
        "Canceled": "Cancelada",
        "Cancelado": "Cancelada",
    }
    changed = False

    for old_name, new_name in renames.items():
        old_status = StatusMembership.query.filter_by(name=old_name).first()
        if not old_status:
            continue

        target_status = StatusMembership.query.filter_by(name=new_name).first()
        if target_status and target_status.id_status_membership != old_status.id_status_membership:
            Membership.query.filter_by(id_status=old_status.id_status_membership).update(
                {"id_status": target_status.id_status_membership}
            )
            db.session.delete(old_status)
        else:
            old_status.name = new_name
        changed = True

    if changed:
        db.session.commit()


def _normalize_invoice_status_names():
    """Unifica los estatus de factura a No pagada y Pagada."""
    renames = {
        "Pending": "No pagada",
        "Overdue": "No pagada",
        "Unpaid": "No pagada",
        "Not paid": "No pagada",
        "Paid": "Pagada",
    }
    changed = False

    for old_name, new_name in renames.items():
        old_status = StatusInvoice.query.filter_by(name_status=old_name).first()
        if not old_status:
            continue

        target_status = StatusInvoice.query.filter_by(name_status=new_name).first()
        if target_status and target_status.id_status != old_status.id_status:
            Invoice.query.filter_by(id_status_invoice=old_status.id_status).update(
                {"id_status_invoice": target_status.id_status}
            )
            db.session.delete(old_status)
        else:
            old_status.name_status = new_name
        changed = True

    if changed:
        db.session.commit()


def _normalize_blood_types():
    """Unifica el catalogo blood a los 6 tipos canonicos con IDs fijos: 1=A+, 2=A-,
    3=B+, 4=B-, 5=O-, 6=O+. Crea los que falten, borra extras no canonicos sin uso, y
    reubica cada tipo a su ID deseado usando un offset temporal para evitar colisiones
    de PK entre si mismos (aqui los IDs existentes pueden estar en cualquier orden).
    """
    canonical_order = ["A+", "A-", "B+", "B-", "O-", "O+"]
    changed = False

    for name in canonical_order:
        _, created = _first_or_create(Blood, description_blood=name)
        changed = changed or created
    if changed:
        db.session.commit()

    extra_bloods = Blood.query.filter(~Blood.description_blood.in_(canonical_order)).all()
    for blood in extra_bloods:
        in_use = (
            Athlete.query.filter_by(id_blood=blood.id_blood).first()
            or Coach.query.filter_by(id_blood=blood.id_blood).first()
        )
        if in_use:
            continue
        db.session.delete(blood)
        changed = True
    if changed:
        db.session.commit()

    desired_ids = {name: index + 1 for index, name in enumerate(canonical_order)}
    current_ids = {
        blood.description_blood: blood.id_blood
        for blood in Blood.query.filter(Blood.description_blood.in_(canonical_order)).all()
    }
    if current_ids == desired_ids:
        return

    offset = 1000
    for name, old_id in current_ids.items():
        temp_id = old_id + offset
        Athlete.query.filter_by(id_blood=old_id).update({"id_blood": temp_id})
        Coach.query.filter_by(id_blood=old_id).update({"id_blood": temp_id})
        Blood.query.filter_by(id_blood=old_id).update({"id_blood": temp_id})
    db.session.commit()

    for name, desired_id in desired_ids.items():
        temp_id = current_ids[name] + offset
        Athlete.query.filter_by(id_blood=temp_id).update({"id_blood": desired_id})
        Coach.query.filter_by(id_blood=temp_id).update({"id_blood": desired_id})
        Blood.query.filter_by(id_blood=temp_id).update({"id_blood": desired_id})
    db.session.commit()


def seed_minimum_catalogs():
    """Seed idempotente de catalogos minimos para autenticacion y CRUD base."""
    created_any = False

    _normalize_role_names()
    _normalize_box_status_names()
    _normalize_athlete_status_names()
    _normalize_coach_status_names()
    _normalize_reservation_status_names()
    _normalize_membership_status_names()
    _normalize_invoice_status_names()
    _normalize_blood_types()

    root_role, created = _first_or_create(
        Role,
        name="Root",
        defaults={"description": "Superusuario de la plataforma: crea boxes y administradores"},
    )
    created_any = created_any or created
    if created:
        db.session.flush()

    _, created = _first_or_create(
        Role,
        name="Admin",
        defaults={"description": "Administrador del sistema"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        Role,
        name="Coach",
        defaults={"description": "Entrenador"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        Role,
        name="Atleta",
        defaults={"description": "Atleta"},
    )
    created_any = created_any or created

    active_status, created = _first_or_create(BoxStatus, description="Activo")
    created_any = created_any or created
    if created:
        db.session.flush()

    _, created = _first_or_create(BoxStatus, description="Inactivo")
    created_any = created_any or created

    box, created = _first_or_create(
        Box,
        name="Box Principal",
        defaults={"id_status": active_status.id_box_status},
    )
    created_any = created_any or created
    if box.id_status is None and active_status.id_box_status is not None:
        box.id_status = active_status.id_box_status
        created_any = True

    _, created = _first_or_create(
        StatusUser,
        name="Active",
        defaults={"description": "Usuario activo"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusAthlete,
        description_status_athlete="Activo",
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusAthlete,
        description_status_athlete="Suspendido",
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusAthlete,
        description_status_athlete="Inactivo",
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusAthlete,
        description_status_athlete="Cortesía",
    )
    created_any = created_any or created

    for description in ("Activo", "Suspendido", "Inactivo"):
        _, created = _first_or_create(StatusCoach, description=description)
        created_any = created_any or created

    for name in ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"):
        _, created = _first_or_create(Weekday, name=name)
        created_any = created_any or created

    for description in ("Activa", "Cancelada"):
        _, created = _first_or_create(StatusClass, description=description)
        created_any = created_any or created

    _, created = _first_or_create(
        StatusReservation,
        name="Reservada",
        defaults={"description": "Reservacion activa"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusReservation,
        name="Cancelada",
        defaults={"description": "Reservacion cancelada"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusMembership,
        name="Activa",
        defaults={"description": "Membresia activa"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusMembership,
        name="Suspendida",
        defaults={"description": "Membresia suspendida"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusMembership,
        name="Cancelada",
        defaults={"description": "Membresia cancelada"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusPayment,
        name="Completed",
        defaults={"description": "Pago confirmado"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusPayment,
        name="Pending",
        defaults={"description": "Pago pendiente"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusInvoice,
        name_status="No pagada",
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusInvoice,
        name_status="Pagada",
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusDiscount,
        description="Active",
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusDiscount,
        description="Inactive",
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusExercise,
        description_status_exercise="Active",
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusExercise,
        description_status_exercise="Inactive",
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusWarmup,
        name_status="Active",
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusStrength,
        name_status="Active",
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusSkill,
        name_status="Active",
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusComplementary,
        name_status="Active",
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusCooldown,
        name_status="Active",
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusPlanning,
        name="Pending",
        defaults={"description": "Planificacion pendiente"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusPlanning,
        name="Approved",
        defaults={"description": "Planificacion aprobada"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusPlanning,
        name="Published",
        defaults={"description": "Planificacion publicada"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        BlockType,
        name="Warmup",
        defaults={"description": "Bloque de calentamiento"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        BlockType,
        name="Strength",
        defaults={"description": "Bloque de fuerza"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        BlockType,
        name="Skill",
        defaults={"description": "Bloque de habilidad"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        BlockType,
        name="WOD",
        defaults={"description": "Bloque principal del WOD"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        BlockType,
        name="Complementary",
        defaults={"description": "Bloque complementario"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        ExerciseCategory,
        name="General",
        defaults={"description": "Categoria general"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        ExerciseType,
        name="General",
        defaults={"description": "Tipo general"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        MovementPattern,
        name="General",
        defaults={"description": "Patron general"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        ProgressionLevel,
        name="Beginner",
        defaults={"description": "Nivel inicial"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        WodType,
        name="For Time",
        defaults={"description": "Completar en el menor tiempo posible"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        PrType,
        name="Load",
        defaults={"description": "PR por carga levantada"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        PrType,
        name="Time",
        defaults={"description": "PR por tiempo"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        PrType,
        name="Reps",
        defaults={"description": "PR por repeticiones"},
    )
    created_any = created_any or created

    sent_status, created = _first_or_create(
        StatusNotification,
        name="Sent",
        defaults={"description": "Notificacion enviada"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        StatusNotification,
        name="Pending",
        defaults={"description": "Notificacion pendiente"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        TypeNotification,
        name="Membership Expiration Reminder",
        defaults={"description": "Recordatorio de vencimiento de membresia"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        TypeNotification,
        name="Invoice Issued",
        defaults={"description": "Factura de membresia emitida"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        TypeNotification,
        name="Delinquency Alert",
        defaults={"description": "Alerta por morosidad"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        TypeNotification,
        name="Payment Confirmation",
        defaults={"description": "Confirmacion de pago"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        TypeNotification,
        name="Reservation Confirmation",
        defaults={"description": "Confirmacion de reservacion"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        TypeNotification,
        name="Reservation Cancellation",
        defaults={"description": "Cancelacion de reservacion"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        TypeNotification,
        name="Body Measurements Summary",
        defaults={"description": "Resumen de medidas corporales"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        TypeNotification,
        name="PR Summary",
        defaults={"description": "Resumen de PRs"},
    )
    created_any = created_any or created

    _, created = _first_or_create(
        TypeNotification,
        name="Scheduler Run",
        defaults={"description": "Ejecucion del scheduler de notificaciones"},
    )
    created_any = created_any or created

    if box.id_box is not None and sent_status.id_status_notification is not None:
        _, created = _first_or_create(
            NotificationsConfig,
            id_box=box.id_box,
            defaults={"frequency_hours": 24, "enabled": True},
        )
        created_any = created_any or created

    created = _seed_root_user(root_role)
    created_any = created_any or created

    if created_any:
        db.session.commit()
    else:
        db.session.rollback()

    return {
        "seeded": created_any,
        "roles": ["Root", "Admin", "Coach", "Atleta"],
        "box": "Box Principal",
        "status": "Active",
    }
