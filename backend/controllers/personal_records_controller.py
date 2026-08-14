from backend.services.personal_records_service import PersonalRecordsService


class PersonalRecordsController:

    @staticmethod
    def create_personal_record(data):
        try:
            item = PersonalRecordsService.create_personal_record(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "PR creado", "personal_record": item.to_dict()}, 201

    @staticmethod
    def get_personal_record(id_pr):
        item = PersonalRecordsService.get_personal_record(id_pr)
        if not item:
            return {"error": "PR no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_personal_record(id_pr, data):
        try:
            item = PersonalRecordsService.update_personal_record(id_pr, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "PR no encontrado"}, 404

        return {"message": "PR actualizado", "personal_record": item.to_dict()}, 200

    @staticmethod
    def delete_personal_record(id_pr):
        deleted = PersonalRecordsService.delete_personal_record(id_pr)
        if not deleted:
            return {"error": "PR no encontrado"}, 404

        return {"message": "PR eliminado"}, 200

    @staticmethod
    def list_personal_records(id_athlete=None, id_exercise=None, id_pr_type=None, date_from=None, date_to=None):
        try:
            items = PersonalRecordsService.list_personal_records(
                id_athlete=id_athlete,
                id_exercise=id_exercise,
                id_pr_type=id_pr_type,
                date_from=date_from,
                date_to=date_to,
            )
        except ValueError as error:
            return {"error": str(error)}, 400

        return [item.to_dict() for item in items], 200
