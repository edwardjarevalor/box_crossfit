from backend.services.user_profiles_service import UserProfilesService


class UserProfilesController:

    @staticmethod
    def create_profile(data):
        try:
            profile = UserProfilesService.create_profile(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Perfil creado", "profile": profile.to_dict()}, 201

    @staticmethod
    def get_profile(id_profile):
        profile = UserProfilesService.get_profile(id_profile)
        if not profile:
            return {"error": "Perfil no encontrado"}, 404

        return profile.to_dict(), 200

    @staticmethod
    def update_profile(id_profile, data):
        try:
            profile = UserProfilesService.update_profile(id_profile, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not profile:
            return {"error": "Perfil no encontrado"}, 404

        return {"message": "Perfil actualizado", "profile": profile.to_dict()}, 200

    @staticmethod
    def delete_profile(id_profile):
        deleted = UserProfilesService.delete_profile(id_profile)
        if not deleted:
            return {"error": "Perfil no encontrado"}, 404

        return {"message": "Perfil eliminado"}, 200

    @staticmethod
    def list_profiles():
        profiles = UserProfilesService.list_profiles()
        return [profile.to_dict() for profile in profiles], 200
