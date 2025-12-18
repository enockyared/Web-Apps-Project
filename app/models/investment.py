from app.db import db

class Investment(db.Model):
    __tablename__ = "investments"

    id = db.Column(db.Integer, primary_key=True)

    security_symbol = db.Column(db.String(20), nullable=False)
    quantity = db.Column(db.Float, nullable=False, default=0.0)
    purchase_price = db.Column(db.Float, nullable=False, default=0.0)

    portfolio_id = db.Column(db.Integer, db.ForeignKey("portfolios.id"), nullable=False)
    portfolio = db.relationship("Portfolio", back_populates="investments")


    @property
    def symbol(self):
        return self.security_symbol

    @symbol.setter
    def symbol(self, value):
        self.security_symbol = value

    @property
    def avg_price(self):
        return self.purchase_price

    @avg_price.setter
    def avg_price(self, value):
        self.purchase_price = value

    def __repr__(self):
        return f"<Investment {self.security_symbol} qty={self.quantity} price={self.purchase_price}>"
