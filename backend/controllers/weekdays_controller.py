from backend.services.weekdays_service import WeekdaysService


class WeekdaysController:

    @staticmethod
    def create_weekday(data):
        try:
            weekday = WeekdaysService.create_weekday(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Dia creado", "weekday": weekday.to_dict()}, 201

    @staticmethod
    def get_weekday(id_weekday):
        weekday = WeekdaysService.get_weekday(id_weekday)
        if not weekday:
            return {"error": "Dia no encontrado"}, 404

        return weekday.to_dict(), 200

    @staticmethod
    def update_weekday(id_weekday, data):
        try:
            weekday = WeekdaysService.update_weekday(id_weekday, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not weekday:
            return {"error": "Dia no encontrado"}, 404

        return {"message": "Dia actualizado", "weekday": weekday.to_dict()}, 200

    @staticmethod
    def delete_weekday(id_weekday):
        deleted = WeekdaysService.delete_weekday(id_weekday)
        if not deleted:
            return {"error": "Dia no encontrado"}, 404

        return {"message": "Dia eliminado"}, 200

    @staticmethod
    def list_weekdays():
        weekdays = WeekdaysService.list_weekdays()
        return [item.to_dict() for item in weekdays], 200
