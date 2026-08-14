from datetime import date, datetime

from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.body_measurements import BodyMeasurement


class BodyMeasurementsService:

    @staticmethod
    def _parse_date(value):
        if value in (None, ""):
            raise ValueError("date es requerido")

        if isinstance(value, date):
            return value

        raw = str(value).strip()
        try:
            return datetime.strptime(raw, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError("date debe tener formato YYYY-MM-DD")

    @staticmethod
    def create_measurement(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos de la medicion")

        required_fields = ["id_athlete", "date"]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        item = BodyMeasurement(
            id_athlete=data.get("id_athlete"),
            date=BodyMeasurementsService._parse_date(data.get("date")),
            weight=data.get("weight"),
            body_fat=data.get("body_fat"),
            muscle_mass=data.get("muscle_mass"),
            chest=data.get("chest"),
            waist=data.get("waist"),
            hips=data.get("hips"),
            arm=data.get("arm"),
            leg=data.get("leg"),
        )

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear la medicion: valida atleta")

        return item

    @staticmethod
    def get_measurement(id_measurement):
        return BodyMeasurement.query.get(id_measurement)

    @staticmethod
    def update_measurement(id_measurement, data):
        item = BodyMeasurement.query.get(id_measurement)
        if not item:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        if "id_athlete" in data:
            item.id_athlete = data["id_athlete"]
        if "date" in data:
            item.date = BodyMeasurementsService._parse_date(data.get("date"))

        for field in ("weight", "body_fat", "muscle_mass", "chest", "waist", "hips", "arm", "leg"):
            if field in data:
                setattr(item, field, data[field])

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar la medicion")

        return item

    @staticmethod
    def delete_measurement(id_measurement):
        item = BodyMeasurement.query.get(id_measurement)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_measurements(id_athlete=None, date_from=None, date_to=None):
        query = BodyMeasurement.query

        if id_athlete is not None:
            query = query.filter_by(id_athlete=id_athlete)
        if date_from not in (None, ""):
            query = query.filter(BodyMeasurement.date >= BodyMeasurementsService._parse_date(date_from))
        if date_to not in (None, ""):
            query = query.filter(BodyMeasurement.date <= BodyMeasurementsService._parse_date(date_to))

        return query.order_by(BodyMeasurement.date.desc(), BodyMeasurement.id_measurement.desc()).all()
