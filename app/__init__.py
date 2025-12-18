from flask import Flask
from app.config import Config
from app.db import db
from app.routes.users import users_bp
from app.routes.portfolios import portfolios_bp
from app.routes.securities import securities_bp
from app import models  

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)



    app.register_blueprint(users_bp, url_prefix="/users")
    app.register_blueprint(portfolios_bp, url_prefix="/portfolios")
    app.register_blueprint(securities_bp, url_prefix="/securities")


    return app
