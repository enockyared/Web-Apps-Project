from flask import Blueprint, jsonify
from app.models.security import Security

securities_bp = Blueprint("securities", __name__)

@securities_bp.get("/")
def list_securities():
    securities = Security.query.all()
    return jsonify([
        {
            "id": s.id,
            "symbol": s.symbol,
            "issuer": getattr(s, "issuer", None),
            "price": getattr(s, "price", None),
            "available_qty": getattr(s, "available_qty", None),
        }
        for s in securities
    ]), 200
