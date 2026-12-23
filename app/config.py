import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base config"""
    pass

class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///dev.db")



class TestingConfig(Config):
    TESTING = True


class ProductionConfig(Config):
    pass

config_map ={
    "development" : DevelopmentConfig,
    "testing" : TestingConfig,
    "production" : ProductionConfig
}