from ..extensions import db
from ..utils.helpers import iso

ROLE_PRIORITY = ["ADMIN", "INSTRUCTOR", "STUDENT"]

user_roles = db.Table(
    "user_roles",
    db.Column("user_id", db.BigInteger,
              db.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    db.Column("role_id", db.BigInteger,
              db.ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
)


class Role(db.Model):
    __tablename__ = "roles"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), nullable=False, unique=True)

    def to_dict(self):
        return {"id": self.id, "name": self.name}


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    password = db.Column(db.String(255), nullable=False)
    enabled = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime,
                           server_default=db.text("CURRENT_TIMESTAMP"))

    # Loaded together with the user, like FetchType.EAGER in Java
    roles = db.relationship("Role", secondary=user_roles, lazy="selectin")

    @property
    def primary_role(self):
        names = {role.name for role in self.roles}
        for name in ROLE_PRIORITY:
            if name in names:
                return name
        return "STUDENT"

    def to_dict(self):
        # The password hash is never included
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.primary_role,
            "createdAt": iso(self.created_at),
        }