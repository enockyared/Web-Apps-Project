from flask import Blueprint, request, jsonify
from app.db import db
from app.models.portfolio import Portfolio
from app.models.user import User
from app.models.investment import Investment
from app.models.security import Security
from app.models.transaction import TradeTransaction

portfolios_bp = Blueprint("portfolios", __name__)

@portfolios_bp.get("/")
def list_portfolios():
    portfolios = Portfolio.query.all()
    return jsonify(
        [
            {
                "id": p.id,
                "name": p.name,
                "description": p.description,
                "balance": p.balance,
                "user_id": p.user_id,
            }
            for p in portfolios
        ]
    ), 200


@portfolios_bp.post("/")
def create_portfolio():
    data = request.get_json() or {}

    name = data.get("name")
    description = data.get("description")
    balance = data.get("balance", 0.0)
    user_id = data.get("user_id")

    if not name or user_id is None:
        return jsonify({"error": "name and user_id required"}), 400

    user = db.session.get(User, int(user_id))
    if not user:
        return jsonify({"error": "user not found"}), 404

    try:
        p = Portfolio(
            name=name,
            description=description,
            balance=float(balance),
            user_id=user.id,
        )
        db.session.add(p)
        db.session.commit()

        return jsonify(
            {
                "id": p.id,
                "name": p.name,
                "description": p.description,
                "balance": p.balance,
                "user_id": p.user_id,
            }
        ), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@portfolios_bp.get("/<int:portfolio_id>")
def get_portfolio(portfolio_id: int):
    p = db.session.get(Portfolio, portfolio_id)
    if not p:
        return jsonify({"error": "portfolio not found"}), 404

    return jsonify(
        {
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "balance": p.balance,
            "user_id": p.user_id,
        }
    ), 200


@portfolios_bp.delete("/<int:portfolio_id>")
def delete_portfolio(portfolio_id: int):
    p = db.session.get(Portfolio, portfolio_id)
    if not p:
        return jsonify({"error": "portfolio not found"}), 404

    try:
        db.session.delete(p)
        db.session.commit()
        return jsonify({"message": "portfolio deleted"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@portfolios_bp.post("/<int:portfolio_id>/buy")
def buy_security(portfolio_id: int):
    """
    Body: { "symbol": "AAPL", "quantity": 2 }
    """
    p = db.session.get(Portfolio, portfolio_id)
    if not p:
        return jsonify({"error": "portfolio not found"}), 404

    data = request.get_json() or {}
    symbol = (data.get("symbol") or "").upper().strip()
    qty = data.get("quantity")

    if not symbol or qty is None:
        return jsonify({"error": "symbol and quantity required"}), 400

    try:
        qty = float(qty)
    except ValueError:
        return jsonify({"error": "quantity must be a number"}), 400

    if qty <= 0:
        return jsonify({"error": "quantity must be > 0"}), 400

    sec = Security.query.filter_by(symbol=symbol).first()
    if not sec:
        return jsonify({"error": "security not found"}), 404

    price = float(sec.price)
    total_cost = qty * price

    if float(p.balance) < total_cost:
        return jsonify({"error": "insufficient portfolio balance"}), 400

    if sec.available_qty < qty:
        return jsonify({"error": "insufficient market quantity"}), 400

    try:
        p.balance = float(p.balance) - total_cost
        sec.available_qty = float(sec.available_qty) - qty

        inv = Investment.query.filter_by(portfolio_id=p.id, security_symbol=symbol).first()
        if not inv:
            inv = Investment(
                portfolio_id=p.id,
                security_symbol=symbol,
                quantity=0.0,
                purchase_price=0.0,
            )
            db.session.add(inv)

        old_qty = float(inv.quantity)
        old_price = float(inv.purchase_price)
        new_qty = old_qty + qty

        inv.purchase_price = ((old_qty * old_price) + (qty * price)) / new_qty
        inv.quantity = new_qty

        tx = TradeTransaction(
            type="BUY",
            symbol=symbol,
            quantity=qty,
            price=price,
            total=total_cost,
            user_id=p.user_id,
            portfolio_id=p.id,
        )
        db.session.add(tx)

        db.session.commit()

        return jsonify(
            {
                "message": "buy executed",
                "portfolio_id": p.id,
                "symbol": symbol,
                "quantity": qty,
                "price": price,
                "total": total_cost,
                "new_portfolio_balance": p.balance,
            }
        ), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@portfolios_bp.post("/<int:portfolio_id>/harvest")
def harvest_security(portfolio_id: int):
    """
    Body: { "symbol": "AAPL", "quantity": 1, "price": 120.0 }
    """
    p = db.session.get(Portfolio, portfolio_id)
    if not p:
        return jsonify({"error": "portfolio not found"}), 404

    data = request.get_json() or {}
    symbol = (data.get("symbol") or "").upper().strip()
    qty = data.get("quantity")
    price = data.get("price")

    if not symbol or qty is None or price is None:
        return jsonify({"error": "symbol, quantity, price required"}), 400

    try:
        qty = float(qty)
        price = float(price)
    except ValueError:
        return jsonify({"error": "quantity and price must be numbers"}), 400

    if qty <= 0 or price <= 0:
        return jsonify({"error": "quantity and price must be > 0"}), 400

    inv = Investment.query.filter_by(portfolio_id=p.id, security_symbol=symbol).first()
    if not inv:
        return jsonify({"error": "no holding found for symbol"}), 404

    if float(inv.quantity) < qty:
        return jsonify({"error": "cannot sell more than owned"}), 400

    proceeds = qty * price

    try:
        inv.quantity = float(inv.quantity) - qty
        if float(inv.quantity) == 0:
            db.session.delete(inv)

        p.balance = float(p.balance) + proceeds

        sec = Security.query.filter_by(symbol=symbol).first()
        if sec:
            sec.available_qty = float(sec.available_qty) + qty

        tx = TradeTransaction(
            type="SELL",
            symbol=symbol,
            quantity=qty,
            price=price,
            total=proceeds,
            user_id=p.user_id,
            portfolio_id=p.id,
        )
        db.session.add(tx)

        db.session.commit()

        return jsonify(
            {
                "message": "harvest executed",
                "portfolio_id": p.id,
                "symbol": symbol,
                "quantity": qty,
                "price": price,
                "total": proceeds,
                "new_portfolio_balance": p.balance,
            }
        ), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
