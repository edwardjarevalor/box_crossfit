import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.app import create_app
from backend.services.notifications_scheduler_service import NotificationsSchedulerService


def main():
    app = create_app()
    with app.app_context():
        result = NotificationsSchedulerService.run_scheduler()
    print(result)


if __name__ == "__main__":
    main()