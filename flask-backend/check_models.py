from sqlalchemy import inspect

from app import create_app
from app.extensions import db
from app.models import User  # importing the package registers every model

app = create_app()

with app.app_context():
    inspector = inspect(db.engine)
    db_tables = set(inspector.get_table_names())
    problems = 0

    print("== Every model column must exist in MySQL ==")
    mapped = set()
    for table in db.metadata.sorted_tables:
        mapped.add(table.name)
        if table.name not in db_tables:
            print(f"{table.name:28} MISSING TABLE")
            problems += 1
            continue
        db_cols = {c["name"] for c in inspector.get_columns(table.name)}
        model_cols = {c.name for c in table.columns}
        invented = sorted(model_cols - db_cols)
        unmapped = sorted(db_cols - model_cols)
        if invented:
            problems += 1
            print(f"{table.name:28} PROBLEM, not in MySQL: {invented}")
        elif unmapped:
            print(f"{table.name:28} ok (unmapped DB columns: {unmapped})")
        else:
            print(f"{table.name:28} ok")

    print("\nTables with no model (expected):", sorted(db_tables - mapped))

    print("\n== User roles read through the relationship ==")
    for user in db.session.scalars(db.select(User).order_by(User.id)):
        print(f"user {user.id}: {user.primary_role}")

    print("\nRESULT:", "all good" if problems == 0 else f"{problems} problem(s)")