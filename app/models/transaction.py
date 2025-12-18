from datetime import datetime
from app.db import db

class TradeTransaction(db.Model):
    __tablename__ = "trade_transactions"

    id = db.Column(db.Integer, primary_key=True)

    type = db.Column(db.String(10), nullable=False)   
    symbol = db.Column(db.String(20), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)
    total = db.Column(db.Float, nullable=False)     

    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    portfolio_id = db.Column(db.Integer, db.ForeignKey("portfolios.id"), nullable=False)

    user = db.relationship("User", back_populates="transactions")
    portfolio = db.relationship("Portfolio", back_populates="transactions")

    def __repr__(self):
        return f"<TradeTransaction {self.type} {self.symbol} qty={self.quantity} total={self.total}>"
