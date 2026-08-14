from backend.app import create_app
import os

app = create_app()
print(app.template_folder)
print(os.path.exists(os.path.join(app.template_folder, 'frontend_login.html')))
print(os.listdir(app.template_folder))
