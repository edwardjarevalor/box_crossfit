from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.athletes import Athlete
from backend.models.catalog_conditions import CatalogCondition
from backend.models.medical_conditions import MedicalCondition


class MedicalConditionsService:

    @staticmethod
    def _parse_condition_ids(data):
        # Soporta un solo id_condition (retrocompatibilidad) o varios id_conditions.
        if "id_conditions" in data and data["id_conditions"] is not None:
            raw_ids = data["id_conditions"]
            if not isinstance(raw_ids, list):
                raise ValueError("id_conditions debe ser una lista de IDs")
            condition_ids = raw_ids
        else:
            condition_ids = [data.get("id_condition")]

        parsed_ids = []
        seen = set()
        for value in condition_ids:
            if value in (None, ""):
                continue
            try:
                parsed = int(value)
            except (TypeError, ValueError):
                raise ValueError("Todos los IDs de condición deben ser numéricos")
            if parsed not in seen:
                parsed_ids.append(parsed)
                seen.add(parsed)

        if not parsed_ids:
            raise ValueError("Debes enviar al menos una condición médica")

        return parsed_ids

    @staticmethod
    def _role_name(actor):
        if not actor or not actor.role:
            return ""
        return actor.role.name.strip().lower()

    @staticmethod
    def _athlete_in_scope(id_athlete, actor):
        athlete = Athlete.query.get(id_athlete)
        if not athlete:
            return None
        if actor is not None and MedicalConditionsService._role_name(actor) != "root" and athlete.id_box != actor.id_box:
            return None
        return athlete

    @staticmethod
    def _query_in_scope(actor=None):
        query = MedicalCondition.query.order_by(
            MedicalCondition.id_athlete.asc(),
            MedicalCondition.id_medical_condition.asc(),
        )

        if actor is not None and MedicalConditionsService._role_name(actor) != "root":
            query = query.join(Athlete, MedicalCondition.id_athlete == Athlete.id_athlete).filter(
                Athlete.id_box == actor.id_box
            )

        return query

    @staticmethod
    def _group_rows(rows):
        grouped = {}
        for row in rows:
            athlete_id = row.id_athlete
            if athlete_id not in grouped:
                grouped[athlete_id] = {
                    "id_athlete": athlete_id,
                    "medical_condition_ids": [],
                    "condition_ids": [],
                    "conditions": [],
                }

            grouped[athlete_id]["medical_condition_ids"].append(row.id_medical_condition)
            grouped[athlete_id]["condition_ids"].append(row.id_condition)
            grouped[athlete_id]["conditions"].append(
                {
                    "id_medical_condition": row.id_medical_condition,
                    "id_condition": row.id_condition,
                    "notes": row.notes,
                }
            )

        return list(grouped.values())

    @staticmethod
    def create_medical_condition(data, actor=None):
        if not data:
            raise ValueError("Se requiere un JSON con datos de la condicion medica")

        id_athlete = data.get("id_athlete")
        condition_ids = MedicalConditionsService._parse_condition_ids(data)

        if id_athlete in (None, ""):
            raise ValueError("id_athlete es requerido")

        if not MedicalConditionsService._athlete_in_scope(id_athlete, actor):
            raise ValueError("id_athlete invalido o fuera de tu box")

        existing_catalog_ids = {
            row[0]
            for row in db.session.query(CatalogCondition.id_condition)
            .filter(CatalogCondition.id_condition.in_(condition_ids))
            .all()
        }
        missing_catalog_ids = [item for item in condition_ids if item not in existing_catalog_ids]
        if missing_catalog_ids:
            raise ValueError(
                "Las siguientes condiciones del catálogo no existen: "
                + ", ".join(str(item) for item in missing_catalog_ids)
            )

        existing_pairs = {
            row[0]
            for row in db.session.query(MedicalCondition.id_condition)
            .filter(
                MedicalCondition.id_athlete == id_athlete,
                MedicalCondition.id_condition.in_(condition_ids),
            )
            .all()
        }
        ids_to_create = [item for item in condition_ids if item not in existing_pairs]

        created_items = []
        for id_condition in ids_to_create:
            medical_condition = MedicalCondition(
                id_athlete=id_athlete,
                id_condition=id_condition,
                notes=data.get("notes"),
            )
            db.session.add(medical_condition)
            created_items.append(medical_condition)

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear la condicion medica: valida FK de atleta y catalogo")

        all_rows = MedicalCondition.query.filter_by(id_athlete=id_athlete).order_by(
            MedicalCondition.id_medical_condition.asc()
        ).all()
        grouped_record = MedicalConditionsService._group_rows(all_rows)[0] if all_rows else {
            "id_athlete": id_athlete,
            "medical_condition_ids": [],
            "condition_ids": [],
            "conditions": [],
        }

        return {
            "created": created_items,
            "created_count": len(created_items),
            "skipped_condition_ids": sorted(existing_pairs),
            "record": grouped_record,
        }

    @staticmethod
    def get_medical_condition(id_medical_condition, actor=None):
        medical_condition = MedicalCondition.query.get(id_medical_condition)
        if not medical_condition:
            return None
        if not MedicalConditionsService._athlete_in_scope(medical_condition.id_athlete, actor):
            return None
        return medical_condition

    @staticmethod
    def update_medical_condition(id_medical_condition, data, actor=None):
        medical_condition = MedicalConditionsService.get_medical_condition(id_medical_condition, actor)
        if not medical_condition:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        if "id_athlete" in data and data["id_athlete"] is not None:
            if not MedicalConditionsService._athlete_in_scope(data["id_athlete"], actor):
                raise ValueError("id_athlete invalido o fuera de tu box")

        for field in ("id_athlete", "id_condition", "notes"):
            if field in data:
                setattr(medical_condition, field, data[field])

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar la condicion medica: valida FK de atleta y catalogo")

        return medical_condition

    @staticmethod
    def delete_medical_condition(id_medical_condition, actor=None):
        medical_condition = MedicalConditionsService.get_medical_condition(id_medical_condition, actor)
        if not medical_condition:
            return None

        db.session.delete(medical_condition)
        db.session.commit()
        return True

    @staticmethod
    def clear_athlete_medical_conditions(id_athlete, actor=None):
        if not MedicalConditionsService._athlete_in_scope(id_athlete, actor):
            return None

        rows = MedicalCondition.query.filter_by(id_athlete=id_athlete).all()
        deleted_count = len(rows)
        for row in rows:
            db.session.delete(row)
        db.session.commit()
        return deleted_count

    @staticmethod
    def update_athlete_medical_conditions(id_athlete, data, actor=None):
        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar el registro")

        if not MedicalConditionsService._athlete_in_scope(id_athlete, actor):
            return None

        condition_ids = MedicalConditionsService._parse_condition_ids(data)

        existing_catalog_ids = {
            row[0]
            for row in db.session.query(CatalogCondition.id_condition)
            .filter(CatalogCondition.id_condition.in_(condition_ids))
            .all()
        }
        missing_catalog_ids = [item for item in condition_ids if item not in existing_catalog_ids]
        if missing_catalog_ids:
            raise ValueError(
                "Las siguientes condiciones del catálogo no existen: "
                + ", ".join(str(item) for item in missing_catalog_ids)
            )

        rows = MedicalCondition.query.filter_by(id_athlete=id_athlete).order_by(
            MedicalCondition.id_medical_condition.asc()
        ).all()
        current_ids = {row.id_condition for row in rows}
        target_ids = set(condition_ids)

        # Elimina condiciones que ya no deben estar en el registro del atleta.
        for row in rows:
            if row.id_condition not in target_ids:
                db.session.delete(row)

        # Mantiene o agrega las nuevas condiciones seleccionadas.
        notes_value = data.get("notes")
        for row in rows:
            if row.id_condition in target_ids and notes_value is not None:
                row.notes = notes_value

        for condition_id in condition_ids:
            if condition_id not in current_ids:
                db.session.add(
                    MedicalCondition(
                        id_athlete=id_athlete,
                        id_condition=condition_id,
                        notes=notes_value,
                    )
                )

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el registro de condiciones médicas")

        updated_rows = MedicalCondition.query.filter_by(id_athlete=id_athlete).order_by(
            MedicalCondition.id_medical_condition.asc()
        ).all()
        grouped_record = MedicalConditionsService._group_rows(updated_rows)[0] if updated_rows else {
            "id_athlete": id_athlete,
            "medical_condition_ids": [],
            "condition_ids": [],
            "conditions": [],
        }
        return grouped_record

    @staticmethod
    def list_medical_conditions(actor=None):
        rows = MedicalConditionsService._query_in_scope(actor).all()
        return MedicalConditionsService._group_rows(rows)
