from flask import g

from backend.services.coach_attendance_control_service import CoachAttendanceControlService


class CoachAttendanceControlController:

    @staticmethod
    def register_attendance(data):
        try:
            row = CoachAttendanceControlService.register_attendance(g.current_user.id_user, data)
        except ValueError as error:
            return {"error": str(error)}, 400
        return {"message": "Asistencia registrada", "attendance": row.to_dict()}, 201

    @staticmethod
    def mark_absence(data):
        try:
            row = CoachAttendanceControlService.mark_absence(g.current_user.id_user, data)
        except ValueError as error:
            return {"error": str(error)}, 400
        return {"message": "Ausencia marcada", "attendance": row.to_dict()}, 201

    @staticmethod
    def history_by_class(id_class):
        try:
            payload = CoachAttendanceControlService.history_by_class(g.current_user.id_user, id_class)
        except ValueError as error:
            return {"error": str(error)}, 400
        return payload, 200

    @staticmethod
    def history_by_athlete(id_athlete):
        try:
            payload = CoachAttendanceControlService.history_by_athlete(g.current_user.id_user, id_athlete)
        except ValueError as error:
            return {"error": str(error)}, 400
        return payload, 200
