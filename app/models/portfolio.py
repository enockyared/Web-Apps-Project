from app.db import db

class Portfolio(db.Model):
    __tablename__ = "portfolios"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255), nullable=True)
    balance = db.Column(db.Float, nullable=False, default=0.0)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    user = db.relationship("User", back_populates="portfolios")
    investments = db.relationship("Investment", back_populates="portfolio", cascade="all, delete-orphan", lazy=True)
    transactions = db.relationship("TradeTransaction", back_populates="portfolio", cascade="all, delete-orphan", lazy=True)

    def __repr__(self):
        return f"<Portfolio {self.name} balance={self.balance}>"
