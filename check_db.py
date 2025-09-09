from app import create_app, db
from app.models import User

app = create_app()

with app.app_context():
    users = User.query.all()
    if users:
        for user in users:
            print(f"ID: {user.id}, Username: {user.username}, Email: {user.email}")
    else:
        print("No users found in the database.")