from flask import g

from backend.services.attendance_service import AttendanceService


class AttendanceController:

    @staticmethod
    def create_attendance(data):
        try:
            attendance = AttendanceService.create_attendance(data, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Asistencia registrada", "attendance": attendance.to_dict()}, 201

    @staticmethod
    def get_attendance(id_attendance):
        attendance = AttendanceService.get_attendance(id_attendance, actor=g.current_user)
        if not attendance:
            return {"error": "Asistencia no encontrada"}, 404

        return attendance.to_dict(), 200

    @staticmethod
    def update_attendance(id_attendance, data):
        try:
            attendance = AttendanceService.update_attendance(
                id_attendance, data, actor=g.current_user
            )
        except ValueError as error:
            return {"error": str(error)}, 400

        if not attendance:
            return {"error": "Asistencia no encontrada"}, 404

        return {"message": "Asistencia actualizada", "attendance": attendance.to_dict()}, 200

    @staticmethod
    def delete_attendance(id_attendance):
        deleted = AttendanceService.delete_attendance(id_attendance, actor=g.current_user)
        if not deleted:
            return {"error": "Asistencia no encontrada"}, 404

        return {"message": "Asistencia eliminada"}, 200

    @staticmethod
    def list_attendance():
        records = AttendanceService.list_attendance(actor=g.current_user)
        return [item.to_dict() for item in records], 200
