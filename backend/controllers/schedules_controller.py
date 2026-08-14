from flask import g

from backend.services.schedules_service import SchedulesService


class SchedulesController:

    @staticmethod
    def create_schedule(data):
        try:
            schedule = SchedulesService.create_schedule(data, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Horario creado", "schedule": schedule.to_dict()}, 201

    @staticmethod
    def get_schedule(id_schedule):
        schedule = SchedulesService.get_schedule(id_schedule, actor=g.current_user)
        if not schedule:
            return {"error": "Horario no encontrado"}, 404

        return schedule.to_dict(), 200

    @staticmethod
    def update_schedule(id_schedule, data):
        try:
            schedule = SchedulesService.update_schedule(id_schedule, data, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not schedule:
            return {"error": "Horario no encontrado"}, 404

        return {"message": "Horario actualizado", "schedule": schedule.to_dict()}, 200

    @staticmethod
    def delete_schedule(id_schedule):
        deleted = SchedulesService.delete_schedule(id_schedule, actor=g.current_user)
        if not deleted:
            return {"error": "Horario no encontrado"}, 404

        return {"message": "Horario eliminado"}, 200

    @staticmethod
    def list_schedules():
        schedules = SchedulesService.list_schedules(actor=g.current_user)
        return [item.to_dict() for item in schedules], 200
