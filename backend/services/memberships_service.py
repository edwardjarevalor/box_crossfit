from datetime import date, datetime, timedelta

from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.athletes import Athlete
from backend.models.memberships import Membership
from backend.models.status_memberships import StatusMembership
from backend.models.type_memberships import TypeMembership
from backend.services.athlete_status_service import recalculate_athlete_status


class MembershipsService:

    @staticmethod
    def _member_ids(data, holder_id):
        raw_member_ids = data.get("member_ids", [holder_id])
        if not isinstance(raw_member_ids, list):
            raise ValueError("member_ids debe ser una lista de atletas")
        try:
            member_ids = list(dict.fromkeys(int(member_id) for member_id in raw_member_ids))
        except (TypeError, ValueError):
            raise ValueError("member_ids contiene un atleta invalido")
        if holder_id not in member_ids:
            member_ids.insert(0, holder_id)
        return member_ids

    @staticmethod
    def _validate_membership_members(id_type, member_ids, actor=None):
        membership_type = TypeMembership.query.get(id_type)
        if not membership_type:
            raise ValueError("El tipo de membresia seleccionado no existe")
        if membership_type.plan_kind == "individual" and len(member_ids) != 1:
            raise ValueError("Un plan individual solo admite un atleta")
        if membership_type.plan_kind == "grupal" and len(member_ids) < 2:
            raise ValueError("Un plan grupal requiere al menos 2 atletas")
        if len(member_ids) > membership_type.max_members:
            raise ValueError(f"El plan admite como maximo {membership_type.max_members} integrantes")

        athletes = Athlete.query.filter(Athlete.id_athlete.in_(member_ids)).all()
        if len(athletes) != len(member_ids):
            raise ValueError("Uno o mas atletas seleccionados no existen")
        if actor is not None and any(athlete.id_box != actor.id_box for athlete in athletes):
            raise ValueError("Todos los atletas seleccionados deben pertenecer a tu box")
        return athletes

    @staticmethod
    def _recalculate_members(member_ids):
        for member_id in member_ids:
            recalculate_athlete_status(member_id)

    @staticmethod
    def _parse_date(value, field_name):
        if value in (None, ""):
            raise ValueError(f"{field_name} es requerido")

        if isinstance(value, date):
            return value

        raw = str(value).strip()
        try:
            return datetime.strptime(raw, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError(f"{field_name} debe tener formato YYYY-MM-DD")

    @staticmethod
    def _find_status_id(*names):
        status = (
            StatusMembership.query.filter(StatusMembership.name.in_(list(names)))
            .order_by(StatusMembership.id_status_membership.asc())
            .first()
        )
        return status.id_status_membership if status else None

    @staticmethod
    def create_membership(data, actor=None):
        if not data:
            raise ValueError("Se requiere un JSON con datos de la membresia")

        required_fields = ["id_type", "id_status", "id_athlete", "start_date", "end_date"]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        start_date = MembershipsService._parse_date(data.get("start_date"), "start_date")
        end_date = MembershipsService._parse_date(data.get("end_date"), "end_date")
        if end_date < start_date:
            raise ValueError("end_date debe ser mayor o igual que start_date")
        holder_id = int(data.get("id_athlete"))
        member_ids = MembershipsService._member_ids(data, holder_id)
        members = MembershipsService._validate_membership_members(data.get("id_type"), member_ids, actor)

        membership = Membership(
            id_type=data.get("id_type"),
            id_status=data.get("id_status"),
            id_athlete=holder_id,
            start_date=start_date,
            end_date=end_date,
        )
        membership.members = members

        db.session.add(membership)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear la membresia: valida atleta, tipo y estatus")

        MembershipsService._recalculate_members(member_ids)
        return membership

    @staticmethod
    def get_membership(id_membership, actor=None):
        return MembershipsService._query_in_scope(actor).filter(
            Membership.id_membership == id_membership
        ).first()

    @staticmethod
    def update_membership(id_membership, data, actor=None):
        membership = MembershipsService.get_membership(id_membership, actor=actor)
        if not membership:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")
        old_member_ids = [member.id_athlete for member in membership.members] or [membership.id_athlete]
        holder_id = int(data.get("id_athlete", membership.id_athlete))
        member_ids = MembershipsService._member_ids(data, holder_id) if "member_ids" in data or "id_athlete" in data else old_member_ids
        members = MembershipsService._validate_membership_members(
            data.get("id_type", membership.id_type), member_ids, actor
        )

        for field in ("id_type", "id_status", "id_athlete"):
            if field in data:
                setattr(membership, field, data[field])
        membership.members = members

        if "start_date" in data:
            membership.start_date = MembershipsService._parse_date(data.get("start_date"), "start_date")
        if "end_date" in data:
            membership.end_date = MembershipsService._parse_date(data.get("end_date"), "end_date")

        if membership.end_date < membership.start_date:
            raise ValueError("end_date debe ser mayor o igual que start_date")

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar la membresia: valida atleta, tipo y estatus")

        MembershipsService._recalculate_members(set(old_member_ids) | set(member_ids))
        return membership

    @staticmethod
    def renew_membership(id_membership, data, actor=None):
        membership = MembershipsService.get_membership(id_membership, actor=actor)
        if not membership:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos de renovacion")

        days = data.get("days")
        new_end_date = data.get("new_end_date")

        if days in (None, "") and new_end_date in (None, ""):
            raise ValueError("Debes enviar days o new_end_date para renovar")

        if new_end_date not in (None, ""):
            parsed_end = MembershipsService._parse_date(new_end_date, "new_end_date")
        else:
            try:
                days_int = int(days)
            except (TypeError, ValueError):
                raise ValueError("days debe ser un entero")

            if days_int <= 0:
                raise ValueError("days debe ser mayor que 0")

            base_end = membership.end_date if membership.end_date >= date.today() else date.today()
            parsed_end = base_end + timedelta(days=days_int)

        if parsed_end < membership.start_date:
            raise ValueError("La fecha final renovada no puede ser menor que start_date")

        membership.end_date = parsed_end

        active_id = MembershipsService._find_status_id("Activa", "Active", "Activo")
        if active_id:
            membership.id_status = active_id

        db.session.commit()
        MembershipsService._recalculate_members(
            [member.id_athlete for member in membership.members] or [membership.id_athlete]
        )
        return membership

    @staticmethod
    def list_expiring_memberships(days=7, actor=None):
        try:
            days_int = int(days)
        except (TypeError, ValueError):
            raise ValueError("days debe ser un entero")

        if days_int < 0:
            raise ValueError("days no puede ser negativo")

        today = date.today()
        limit = today + timedelta(days=days_int)

        return (
            MembershipsService._query_in_scope(actor).filter(
                Membership.end_date >= today, Membership.end_date <= limit
            )
            .order_by(Membership.end_date.asc())
            .all()
        )

    @staticmethod
    def list_expired_memberships(actor=None):
        today = date.today()
        return MembershipsService._query_in_scope(actor).filter(
            Membership.end_date < today
        ).order_by(Membership.end_date.asc()).all()

    @staticmethod
    def delete_membership(id_membership, actor=None):
        membership = MembershipsService.get_membership(id_membership, actor=actor)
        if not membership:
            return None

        member_ids = [member.id_athlete for member in membership.members] or [membership.id_athlete]
        db.session.delete(membership)
        db.session.commit()
        MembershipsService._recalculate_members(member_ids)
        return True

    @staticmethod
    def list_memberships(actor=None):
        return MembershipsService._query_in_scope(actor).order_by(Membership.id_membership.asc()).all()

    @staticmethod
    def _query_in_scope(actor=None):
        query = Membership.query
        if actor is not None:
            query = query.join(Athlete).filter(Athlete.id_box == actor.id_box)
        return query

    @staticmethod
    def _validate_athlete(id_athlete, actor=None):
        if actor is None:
            return
        athlete = Athlete.query.get(id_athlete)
        if not athlete or athlete.id_box != actor.id_box:
            raise ValueError("El atleta seleccionado no pertenece a tu box")
