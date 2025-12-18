class Config:
    DEBUG = True
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SQLALCHEMY_DATABASE_URI = (
        "mysql+pymysql://root:Ethiopia518210!@localhost:3306/investment_app"
    )
