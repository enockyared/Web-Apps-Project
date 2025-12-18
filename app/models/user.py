from app.db import db

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)

    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

    balance = db.Column(db.Float, nullable=False, default=0.0)

    portfolios = db.relationship("Portfolio", back_populates="user", cascade="all, delete-orphan", lazy=True)

    transactions = db.relationship("TradeTransaction", back_populates="user", cascade="all, delete-orphan", lazy=True)

    def __repr__(self):
        return f"<User {self.username} balance={self.balance}>"
