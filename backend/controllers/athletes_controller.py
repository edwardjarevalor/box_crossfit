from flask import g

from backend.services.athletes_service import AthletesService


class AthletesController:

    @staticmethod
    def recalculate_statuses():
        updated = AthletesService.recalculate_statuses(actor=g.current_user)
        return {"message": "Estatus recalculados", "updated": updated}, 200

    @staticmethod
    def upload_photo(file_storage):
        try:
            photo_url = AthletesService.save_photo(file_storage)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"photo_url": photo_url}, 201

    @staticmethod
    def create_athlete(data):
        try:
            athlete = AthletesService.create_athlete(data, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Atleta creado", "athlete": athlete.to_dict()}, 201

    @staticmethod
    def get_athlete(id_athlete):
        athlete = AthletesService.get_athlete(id_athlete, actor=g.current_user)
        if not athlete:
            return {"error": "Atleta no encontrado"}, 404

        return athlete.to_dict(), 200

    @staticmethod
    def update_athlete(id_athlete, data):
        try:
            athlete = AthletesService.update_athlete(id_athlete, data, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not athlete:
            return {"error": "Atleta no encontrado"}, 404

        return {"message": "Atleta actualizado", "athlete": athlete.to_dict()}, 200

    @staticmethod
    def delete_athlete(id_athlete):
        try:
            deleted = AthletesService.delete_athlete(id_athlete, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not deleted:
            return {"error": "Atleta no encontrado"}, 404

        return {"message": "Atleta eliminado"}, 200

    @staticmethod
    def list_athletes():
        athletes = AthletesService.list_athletes(actor=g.current_user)
        return [athlete.to_dict() for athlete in athletes], 200
