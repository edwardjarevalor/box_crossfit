import importlib
import os
import pkgutil
import shutil
import tempfile
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, redirect, render_template, request, url_for
from flask_cors import CORS

from backend.app.config import Config
from backend.app.extensions import db
from backend.blueprints.access_blueprint import access_bp
from backend.blueprints.users_blueprint import users_bp
from backend.blueprints.athletes_blueprint import athletes_bp
from backend.blueprints.coaches_blueprint import coaches_bp
from backend.blueprints.boxes_blueprint import boxes_bp
from backend.blueprints.box_status_blueprint import box_status_bp
from backend.blueprints.roles_blueprint import roles_bp
from backend.blueprints.user_profiles_blueprint import user_profiles_bp
from backend.blueprints.blood_blueprint import blood_bp
from backend.blueprints.status_athletes_blueprint import status_athletes_bp
from backend.blueprints.medical_conditions_blueprint import medical_conditions_bp
from backend.blueprints.medical_evaluations_blueprint import medical_evaluations_bp
from backend.blueprints.catalog_conditions_blueprint import catalog_conditions_bp
from backend.blueprints.status_coaches_blueprint import status_coaches_bp
from backend.blueprints.classes_blueprint import classes_bp
from backend.blueprints.schedules_blueprint import schedules_bp
from backend.blueprints.weekdays_blueprint import weekdays_bp
from backend.blueprints.status_classes_blueprint import status_classes_bp
from backend.blueprints.reservations_blueprint import reservations_bp
from backend.blueprints.status_reservations_blueprint import status_reservations_bp
from backend.blueprints.attendance_blueprint import attendance_bp
from backend.blueprints.type_memberships_blueprint import type_memberships_bp
from backend.blueprints.status_memberships_blueprint import status_memberships_bp
from backend.blueprints.memberships_blueprint import memberships_bp
from backend.blueprints.payment_methods_blueprint import payment_methods_bp
from backend.blueprints.status_invoices_blueprint import status_invoices_bp
from backend.blueprints.invoices_blueprint import invoices_bp
from backend.blueprints.payments_blueprint import payments_bp
from backend.blueprints.discounts_blueprint import discounts_bp
from backend.blueprints.payment_discounts_blueprint import payment_discounts_bp
from backend.blueprints.exercise_categories_blueprint import exercise_categories_bp
from backend.blueprints.exercise_types_blueprint import exercise_types_bp
from backend.blueprints.movement_patterns_blueprint import movement_patterns_bp
from backend.blueprints.progression_levels_blueprint import progression_levels_bp
from backend.blueprints.wod_types_blueprint import wod_types_bp
from backend.blueprints.exercises_blueprint import exercises_bp
from backend.blueprints.wods_blueprint import wods_bp
from backend.blueprints.wod_exercises_blueprint import wod_exercises_bp
from backend.blueprints.warmups_blueprint import warmups_bp
from backend.blueprints.warmup_exercises_blueprint import warmup_exercises_bp
from backend.blueprints.strengths_blueprint import strengths_bp
from backend.blueprints.strength_exercises_blueprint import strength_exercises_bp
from backend.blueprints.skills_blueprint import skills_bp
from backend.blueprints.skill_exercises_blueprint import skill_exercises_bp
from backend.blueprints.complementaries_blueprint import complementaries_bp
from backend.blueprints.complementary_exercises_blueprint import complementary_exercises_bp
from backend.blueprints.cooldowns_blueprint import cooldowns_bp
from backend.blueprints.cooldown_exercises_blueprint import cooldown_exercises_bp
from backend.blueprints.class_sessions_blueprint import class_sessions_bp
from backend.blueprints.planning_control_blueprint import planning_control_bp
from backend.blueprints.body_measurements_blueprint import body_measurements_bp
from backend.blueprints.pr_types_blueprint import pr_types_bp
from backend.blueprints.personal_records_blueprint import personal_records_bp
from backend.blueprints.audit_log_json_blueprint import audit_log_json_bp
from backend.blueprints.notifications_config_blueprint import notifications_config_bp
from backend.blueprints.notifications_log_blueprint import notifications_log_bp
from backend.blueprints.notifications_scheduler_blueprint import notifications_scheduler_bp
from backend.blueprints.coach_dashboard_blueprint import coach_dashboard_bp
from backend.blueprints.coach_athlete_insights_blueprint import coach_athlete_insights_bp
from backend.blueprints.coach_attendance_control_blueprint import coach_attendance_control_bp
from backend.blueprints.coach_notifications_blueprint import coach_notifications_bp
from backend.blueprints.coach_training_library_blueprint import coach_training_library_bp
from backend.blueprints.athlete_app_blueprint import athlete_app_bp
from backend.utils.seed_data import seed_minimum_catalogs
from backend.utils.auth_utils import decode_access_token, is_box_active, is_token_revoked


load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def _import_all_models():
    """Importa todos los modelos para que SQLAlchemy registre metadata completa."""
    import backend.models as models_pkg

    for module in pkgutil.iter_modules(models_pkg.__path__):
        importlib.import_module(f"backend.models.{module.name}")


def _sync_sqlite_columns():
    """Sincroniza columnas faltantes en SQLite para cambios incrementales de modelo."""
    if db.engine.url.get_backend_name() != "sqlite":
        return

    expected_columns = {
        "athletes": {"id_blood": "INTEGER", "photo_url": "TEXT", "id_box": "INTEGER", "cedula": "VARCHAR(30)"},
        "coaches": {"id_blood": "INTEGER", "id_box": "INTEGER", "cedula": "VARCHAR(30)", "birthdate": "DATE"},
        "classes": {"id_class_type": "INTEGER"},
        "schedules": {"id_coach": "INTEGER"},
        "reservations": {"id_schedule": "INTEGER"},
        "payment_discounts": {"id_discount": "INTEGER"},
        "payments": {"id_invoice": "INTEGER", "receipt_url": "TEXT"},
        "invoices": {
            "invoice_number": "VARCHAR(32)",
            "subtotal_amount": "NUMERIC",
            "discount_amount": "NUMERIC DEFAULT 0",
            "discount_description": "TEXT",
            "period_start": "DATE",
            "period_end": "DATE",
        },
        "complementary": {"id_status": "INTEGER"},
        "exercises": {"id_status": "INTEGER"},
        "skills": {"id_status": "INTEGER"},
        "strengths": {"id_status": "INTEGER"},
        "warmups": {"id_status": "INTEGER"},
        "warmup_exercises": {
            "reps": "INTEGER",
            "rounds": "INTEGER",
            "time": "VARCHAR(20)",
            "distance": "VARCHAR(20)",
            "weight": "VARCHAR(20)",
        },
        "strength_exercises": {
            "reps": "INTEGER",
            "rounds": "INTEGER",
            "time": "VARCHAR(20)",
            "weight": "VARCHAR(20)",
        },
        "skill_exercises": {
            "reps": "INTEGER",
            "rounds": "INTEGER",
            "time": "VARCHAR(20)",
            "weight": "VARCHAR(20)",
        },
        "wod_exercises": {
            "reps": "INTEGER",
            "rounds": "INTEGER",
            "time": "VARCHAR(20)",
            "distance": "VARCHAR(20)",
            "weight": "VARCHAR(20)",
        },
        "complementary_exercises": {
            "reps": "INTEGER",
            "rounds": "INTEGER",
            "time": "VARCHAR(20)",
            "distance": "VARCHAR(20)",
            "weight": "VARCHAR(20)",
        },
        "cooldown_exercises": {
            "reps": "INTEGER",
            "rounds": "INTEGER",
            "time": "VARCHAR(20)",
            "distance": "VARCHAR(20)",
            "weight": "VARCHAR(20)",
        },
        "discounts": {
            "application_rule": "TEXT",
            "valid_from": "DATE",
            "valid_until": "DATE",
            "min_payment_amount": "NUMERIC",
        },
        "planning_control": {
            "expected_pattern_id": "INTEGER",
            "expected_category_id": "INTEGER",
            "min_progression_id": "INTEGER",
            "max_progression_id": "INTEGER",
            "max_exercises": "INTEGER",
        },
        "attendance": {
            "attended": "BOOLEAN",
            "absence_note": "TEXT",
            "id_reservation": "INTEGER",
        },
        "users": {"is_active": "BOOLEAN DEFAULT 1"},
        "type_memberships": {
            "plan_kind": "VARCHAR(20) NOT NULL DEFAULT 'individual'",
            "max_members": "INTEGER NOT NULL DEFAULT 1",
            "price": "NUMERIC NOT NULL DEFAULT 0",
        },
        "medical_evaluations": {
            "evaluation_date": "DATE",
        },
    }

    conn = db.engine.raw_connection()
    try:
        cursor = conn.cursor()
        for table_name, columns in expected_columns.items():
            cursor.execute(f"PRAGMA table_info({table_name})")
            existing = {row[1] for row in cursor.fetchall()}
            if not existing:
                continue

            for column, column_type in columns.items():
                if column not in existing:
                    cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column} {column_type}")

        _migrate_coach_assignment_to_schedules(cursor)

        cursor.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_athletes_cedula_unique ON athletes (cedula)"
        )
        cursor.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_coaches_cedula_unique ON coaches (cedula)"
        )
        conn.commit()
    finally:
        conn.close()


def _migrate_coach_assignment_to_schedules(cursor):
    """Mueve el coach de clases a horarios preservando los horarios existentes."""
    cursor.execute("PRAGMA table_info(classes)")
    class_columns = {row[1] for row in cursor.fetchall()}
    if "id_coach" not in class_columns:
        return

    cursor.execute(
        """
        UPDATE schedules
        SET id_coach = (
            SELECT id_coach FROM classes WHERE classes.id_class = schedules.id_class
        )
        WHERE id_coach IS NULL
        """
    )
    cursor.execute("PRAGMA foreign_keys=OFF")
    cursor.execute(
        """
        CREATE TABLE classes_tmp_coach_migration (
            id_class INTEGER PRIMARY KEY,
            id_box INTEGER NOT NULL REFERENCES boxes (id_box),
            id_class_type INTEGER REFERENCES class_types (id_class_type),
            name VARCHAR(100) NOT NULL,
            capacity INTEGER NOT NULL
        )
        """
    )
    cursor.execute(
        """
        INSERT INTO classes_tmp_coach_migration (id_class, id_box, id_class_type, name, capacity)
        SELECT id_class, id_box, id_class_type, name, capacity FROM classes
        """
    )
    cursor.execute("DROP TABLE classes")
    cursor.execute("ALTER TABLE classes_tmp_coach_migration RENAME TO classes")
    cursor.execute("PRAGMA foreign_keys=ON")


def _relax_users_id_box_not_null():
    """El usuario root no pertenece a ningun box; relaja el NOT NULL heredado en SQLite."""
    if db.engine.url.get_backend_name() != "sqlite":
        return

    conn = db.engine.raw_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(users)")
        columns = cursor.fetchall()
        if not columns:
            return

        id_box_column = next((col for col in columns if col[1] == "id_box"), None)
        if not id_box_column or id_box_column[3] == 0:
            return

        cursor.execute("PRAGMA foreign_keys=OFF")
        cursor.execute(
            """
            CREATE TABLE users_tmp_migration (
                id_user INTEGER PRIMARY KEY,
                username VARCHAR(100) NOT NULL UNIQUE,
                password VARCHAR(200) NOT NULL,
                email VARCHAR(120) NOT NULL UNIQUE,
                id_role INTEGER NOT NULL REFERENCES roles (id_role),
                id_box INTEGER REFERENCES boxes (id_box),
                is_active BOOLEAN NOT NULL DEFAULT 1,
                created_at DATETIME,
                updated_at DATETIME
            )
            """
        )
        cursor.execute(
            "INSERT INTO users_tmp_migration "
            "(id_user, username, password, email, id_role, id_box, is_active, created_at, updated_at) "
            "SELECT id_user, username, password, email, id_role, id_box, COALESCE(is_active, 1), created_at, updated_at FROM users"
        )
        cursor.execute("DROP TABLE users")
        cursor.execute("ALTER TABLE users_tmp_migration RENAME TO users")
        cursor.execute("PRAGMA foreign_keys=ON")
        conn.commit()
    finally:
        conn.close()


def _backfill_athlete_coach_box():
    """Asigna id_box a atletas/coaches existentes (creados antes de esta migracion)."""
    from backend.models.athletes import Athlete
    from backend.models.boxes import Box
    from backend.models.coaches import Coach
    from backend.models.user_profiles import UserProfile
    from backend.models.users import User

    single_box_id = None
    boxes = Box.query.with_entities(Box.id_box).all()
    if len(boxes) == 1:
        single_box_id = boxes[0][0]

    changed = False

    for athlete in Athlete.query.filter(Athlete.id_box.is_(None)).all():
        profile = UserProfile.query.filter_by(id_athlete=athlete.id_athlete).first()
        if profile:
            user = User.query.get(profile.id_user)
            if user and user.id_box is not None:
                athlete.id_box = user.id_box
                changed = True
                continue
        if single_box_id is not None:
            athlete.id_box = single_box_id
            changed = True

    for coach in Coach.query.filter(Coach.id_box.is_(None)).all():
        profile = UserProfile.query.filter_by(id_coach=coach.id_coach).first()
        if profile:
            user = User.query.get(profile.id_user)
            if user and user.id_box is not None:
                coach.id_box = user.id_box
                changed = True
                continue
        if single_box_id is not None:
            coach.id_box = single_box_id
            changed = True

    if changed:
        db.session.commit()
    else:
        db.session.rollback()


def _register_blueprints(app):
    app.register_blueprint(access_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(athletes_bp)
    app.register_blueprint(coaches_bp)
    app.register_blueprint(boxes_bp)
    app.register_blueprint(box_status_bp)
    app.register_blueprint(roles_bp)
    app.register_blueprint(user_profiles_bp)
    app.register_blueprint(blood_bp)
    app.register_blueprint(status_athletes_bp)
    app.register_blueprint(medical_conditions_bp)
    app.register_blueprint(medical_evaluations_bp)
    app.register_blueprint(catalog_conditions_bp)
    app.register_blueprint(status_coaches_bp)
    app.register_blueprint(classes_bp)
    app.register_blueprint(schedules_bp)
    app.register_blueprint(weekdays_bp)
    app.register_blueprint(status_classes_bp)
    app.register_blueprint(reservations_bp)
    app.register_blueprint(status_reservations_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(type_memberships_bp)
    app.register_blueprint(status_memberships_bp)
    app.register_blueprint(memberships_bp)
    app.register_blueprint(payment_methods_bp)
    app.register_blueprint(status_invoices_bp)
    app.register_blueprint(invoices_bp)
    app.register_blueprint(payments_bp)
    app.register_blueprint(discounts_bp)
    app.register_blueprint(payment_discounts_bp)
    app.register_blueprint(exercise_categories_bp)
    app.register_blueprint(exercise_types_bp)
    app.register_blueprint(movement_patterns_bp)
    app.register_blueprint(progression_levels_bp)
    app.register_blueprint(wod_types_bp)
    app.register_blueprint(exercises_bp)
    app.register_blueprint(wods_bp)
    app.register_blueprint(wod_exercises_bp)
    app.register_blueprint(warmups_bp)
    app.register_blueprint(warmup_exercises_bp)
    app.register_blueprint(strengths_bp)
    app.register_blueprint(strength_exercises_bp)
    app.register_blueprint(skills_bp)
    app.register_blueprint(skill_exercises_bp)
    app.register_blueprint(complementaries_bp)
    app.register_blueprint(complementary_exercises_bp)
    app.register_blueprint(cooldowns_bp)
    app.register_blueprint(cooldown_exercises_bp)
    app.register_blueprint(class_sessions_bp)
    app.register_blueprint(planning_control_bp)
    app.register_blueprint(body_measurements_bp)
    app.register_blueprint(pr_types_bp)
    app.register_blueprint(personal_records_bp)
    app.register_blueprint(audit_log_json_bp)
    app.register_blueprint(notifications_config_bp)
    app.register_blueprint(notifications_log_bp)
    app.register_blueprint(notifications_scheduler_bp)
    app.register_blueprint(coach_dashboard_bp)
    app.register_blueprint(coach_athlete_insights_bp)
    app.register_blueprint(coach_attendance_control_bp)
    app.register_blueprint(coach_notifications_bp)
    app.register_blueprint(coach_training_library_bp)
    app.register_blueprint(athlete_app_bp)


def _normalize_database_uri(app):
    def _is_writable_dir(path: Path) -> bool:
        try:
            path.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=str(path), prefix=".rwtest_", delete=True):
                pass
            return True
        except OSError:
            return False

    def _pick_sqlite_root() -> Path:
        env_dir = (os.getenv("SQLITE_DB_DIR") or "").strip().strip('"').strip("'")
        candidates = []
        if env_dir:
            candidates.append(Path(env_dir))

        # En Railway, /data suele ser el volumen persistente.
        candidates.append(Path("/data"))
        candidates.append(Path(app.instance_path))
        candidates.append(Path("/tmp"))

        for candidate in candidates:
            if _is_writable_dir(candidate):
                return candidate

        return Path("/tmp")

    def _bootstrap_sqlite_if_missing(target_db: Path):
        if target_db.exists():
            return

        legacy_dir = Path(app.instance_path)
        legacy_candidates = [legacy_dir / target_db.name]
        legacy_candidates.extend(sorted(legacy_dir.glob(f"{target_db.name}.bak_*"), reverse=True))
        legacy_candidates.append(Path("/tmp") / target_db.name)

        for source in legacy_candidates:
            if source.exists() and source.is_file():
                shutil.copy2(source, target_db)
                app.logger.info("SQLite bootstrap: copiado %s -> %s", source.as_posix(), target_db.as_posix())
                return

    uri = str(app.config.get("SQLALCHEMY_DATABASE_URI") or "").strip().strip('"').strip("'")
    if not uri:
        return

    if uri.startswith("postgres://"):
        uri = "postgresql://" + uri[len("postgres://"):]

    if uri.startswith("sqlite:///"):
        sqlite_target = uri[len("sqlite:///"):]
        if sqlite_target and sqlite_target != ":memory:":
            if sqlite_target.startswith("/"):
                db_path = Path(sqlite_target)
                if not _is_writable_dir(db_path.parent):
                    db_path = Path("/tmp") / db_path.name
            else:
                db_path = _pick_sqlite_root() / sqlite_target

            db_path.parent.mkdir(parents=True, exist_ok=True)
            _bootstrap_sqlite_if_missing(db_path)
            uri = f"sqlite:///{db_path.as_posix()}"

    app.config["SQLALCHEMY_DATABASE_URI"] = uri


def create_app(config_object=Config):
    project_root = Path(__file__).resolve().parents[2]
    app = Flask(
        __name__,
        template_folder=str(project_root / "frontend" / "templates"),
        static_folder=str(project_root / "frontend" / "static"),
        static_url_path="/static",
    )
    app.config.from_object(config_object)
    _normalize_database_uri(app)

    origins = [origin.strip() for origin in app.config.get("CORS_ORIGINS", "").split(",") if origin.strip()]
    if origins:
        CORS(app, resources={r"/*": {"origins": origins}}, allow_headers=["Content-Type", "Authorization"])

    db.init_app(app)

    with app.app_context():
        _import_all_models()
        db.create_all()
        _sync_sqlite_columns()
        _relax_users_id_box_not_null()
        seed_minimum_catalogs()
        _backfill_athlete_coach_box()

    _register_blueprints(app)

    role_to_frontend_view = {
        "root": "root",
        "admin": "admin",
        "coach": "coach",
        "atleta": "athlete",
    }

    def _frontend_redirect_error(message):
        return redirect(url_for("frontend_page", error=message))

    def _frontend_session_role():
        token = (request.cookies.get("access_token") or "").strip()
        if not token:
            return None, "Acceso bloqueado. Inicia sesion con tu contrasena."

        if is_token_revoked(token):
            return None, "La sesion fue cerrada. Inicia sesion nuevamente."

        try:
            payload = decode_access_token(token)
        except Exception:
            return None, "Tu sesion no es valida o expiro."

        from backend.models.users import User

        user = User.query.get(payload.get("id_user"))
        if not user:
            return None, "Usuario no encontrado. Inicia sesion otra vez."

        if not is_box_active(user.id_box):
            return None, "Box inactivo. Acceso bloqueado."

        role_name = (user.role.name if user.role else "").strip().lower()
        return role_to_frontend_view.get(role_name), None

    def _guard_frontend_view(expected_view):
        resolved_view, error = _frontend_session_role()
        if error:
            return _frontend_redirect_error(error)

        if resolved_view != expected_view:
            return _frontend_redirect_error("No tienes permiso para esa vista.")

        return None

    @app.route("/")
    def home():
        return render_template("frontend_login.html")

    @app.route("/health")
    def health():
        return {"status": "ok", "service": "box_crossfit-backend"}, 200

    @app.route("/healthz")
    def healthz():
        return {"status": "ok"}, 200

    @app.route("/ping")
    def ping():
        return "pong", 200

    @app.route("/frontend")
    def frontend_page():
        return render_template("frontend_login.html")

    @app.route("/frontend/root")
    def frontend_root():
        guard_result = _guard_frontend_view("root")
        if guard_result is not None:
            return guard_result
        return render_template("root/dashboard.html", nav_view="root")

    @app.route("/frontend/admin")
    def frontend_admin():
        guard_result = _guard_frontend_view("admin")
        if guard_result is not None:
            return guard_result
        return render_template("admin/dashboard.html", nav_view="admin")

    @app.route("/frontend/admin/users-roles")
    def frontend_admin_users_roles():
        guard_result = _guard_frontend_view("admin")
        if guard_result is not None:
            return guard_result
        return render_template("admin/users_roles.html", nav_view="admin")

    @app.route("/frontend/admin/athletes")
    def frontend_admin_athletes():
        guard_result = _guard_frontend_view("admin")
        if guard_result is not None:
            return guard_result
        return render_template("admin/athletes.html", nav_view="admin")

    @app.route("/frontend/admin/coaches")
    def frontend_admin_coaches():
        guard_result = _guard_frontend_view("admin")
        if guard_result is not None:
            return guard_result
        return render_template("admin/coaches.html", nav_view="admin")

    @app.route("/frontend/admin/classes-schedules")
    def frontend_admin_classes_schedules():
        guard_result = _guard_frontend_view("admin")
        if guard_result is not None:
            return guard_result
        return render_template("admin/classes_schedules.html", nav_view="admin")

    @app.route("/frontend/admin/reservations-attendance")
    def frontend_admin_reservations_attendance():
        guard_result = _guard_frontend_view("admin")
        if guard_result is not None:
            return guard_result
        return render_template("admin/reservations_attendance.html", nav_view="admin")

    @app.route("/frontend/admin/billing-memberships")
    def frontend_admin_billing_memberships():
        guard_result = _guard_frontend_view("admin")
        if guard_result is not None:
            return guard_result
        return render_template("admin/billing_memberships.html", nav_view="admin")

    @app.route("/frontend/admin/memberships")
    def frontend_admin_memberships():
        guard_result = _guard_frontend_view("admin")
        if guard_result is not None:
            return guard_result
        return render_template("admin/billing_memberships.html", nav_view="admin")

    @app.route("/frontend/admin/training-wods")
    def frontend_admin_training_wods():
        guard_result = _guard_frontend_view("admin")
        if guard_result is not None:
            return guard_result
        return render_template("admin/training_wods.html", nav_view="admin")

    @app.route("/frontend/admin/class-sessions")
    def frontend_admin_class_sessions():
        guard_result = _guard_frontend_view("admin")
        if guard_result is not None:
            return guard_result
        return render_template("admin/class_sessions.html", nav_view="admin")

    @app.route("/frontend/admin/payments-invoices")
    def frontend_admin_payments_invoices():
        guard_result = _guard_frontend_view("admin")
        if guard_result is not None:
            return guard_result
        return render_template("admin/payments_invoices.html", nav_view="admin")

    @app.route("/frontend/coach")
    def frontend_coach():
        guard_result = _guard_frontend_view("coach")
        if guard_result is not None:
            return guard_result
        return render_template("coach/dashboard.html", nav_view="coach")

    @app.route("/frontend/athlete")
    def frontend_athlete():
        guard_result = _guard_frontend_view("athlete")
        if guard_result is not None:
            return guard_result
        return render_template("athlete/home.html", nav_view="athlete")

    @app.route("/frontend/dashboard-data")
    def frontend_dashboard_data():
        from backend.models.athletes import Athlete
        from backend.models.classes import Class
        from backend.models.memberships import Membership
        from backend.models.payments import Payment

        stats = {
            "athletes": Athlete.query.count(),
            "classes": Class.query.count(),
            "memberships": Membership.query.count(),
            "payments": Payment.query.count(),
        }

        modules = [
            {"name": "Usuarios", "description": "Administración de accesos, roles y permisos", "endpoint": "/users"},
            {"name": "Atletas", "description": "Perfil, rendimiento y seguimiento", "endpoint": "/athletes"},
            {"name": "Coaches", "description": "Gestión de entrenadores y supervisión", "endpoint": "/coaches"},
            {"name": "Boxes", "description": "Administración de sedes y operación", "endpoint": "/boxes"},
            {"name": "Clases", "description": "Programación, reservas y asistencia", "endpoint": "/classes"},
            {"name": "Reservas", "description": "Control de cupos y confirmaciones", "endpoint": "/reservations"},
            {"name": "Membresías", "description": "Vigencia, renovación y estado", "endpoint": "/memberships"},
            {"name": "Pagos", "description": "Cobros, facturación y descuentos", "endpoint": "/payments"},
            {"name": "WODs", "description": "Rutinas, ejercicios y planificación", "endpoint": "/wods"},
            {"name": "Notificaciones", "description": "Alertas y comunicaciones del box", "endpoint": "/notifications"},
            {"name": "Reportes", "description": "Indicadores y seguimiento del negocio", "endpoint": "/coach-dashboard"},
            {"name": "Configuración", "description": "Parámetros y preferencias del sistema", "endpoint": "/user-profiles"},
        ]

        return {"stats": stats, "modules": modules}, 200

    return app
