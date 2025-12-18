from app.db import db

class Security(db.Model):
    __tablename__ = "securities"

    id = db.Column(db.Integer, primary_key=True)

    symbol = db.Column(db.String(20), unique=True, nullable=False)
    issuer = db.Column(db.String(100), nullable=True)

    price = db.Column(db.Float, nullable=False, default=0.0)
    available_qty = db.Column(db.Float, nullable=False, default=0.0)

    
    @property
    def name(self):
        return self.issuer

    @name.setter
    def name(self, value):
        self.issuer = value

    def __repr__(self):
        return f"<Security {self.symbol} price={self.price} avail={self.available_qty}>"
