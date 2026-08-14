from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.user_profiles import UserProfile


class UserProfilesService:

    @staticmethod
    def create_profile(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del perfil")

        id_user = data.get("id_user")
        if id_user in (None, ""):
            raise ValueError("id_user es requerido")

        profile = UserProfile(
            id_user=id_user,
            id_athlete=data.get("id_athlete"),
            id_coach=data.get("id_coach"),
        )

        db.session.add(profile)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el perfil: valida referencias de user/athlete/coach")

        return profile

    @staticmethod
    def get_profile(id_profile):
        return UserProfile.query.get(id_profile)

    @staticmethod
    def update_profile(id_profile, data):
        profile = UserProfile.query.get(id_profile)
        if not profile:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        for field in ("id_user", "id_athlete", "id_coach"):
            if field in data:
                setattr(profile, field, data[field])

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el perfil: valida referencias de user/athlete/coach")

        return profile

    @staticmethod
    def delete_profile(id_profile):
        profile = UserProfile.query.get(id_profile)
        if not profile:
            return None

        db.session.delete(profile)
        db.session.commit()
        return True

    @staticmethod
    def list_profiles():
        return UserProfile.query.order_by(UserProfile.id_profile.asc()).all()
