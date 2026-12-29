from flask import Flask
from .extensions import db, migrate
from .config import config_map, Config

def create_app(config_name=None):
    app = Flask(__name__)

    
    selected_name = config_name or "development"
    
    config_class = config_map[selected_name]
    app.config.from_object(config_class)

  

    db.init_app(app)
    migrate.init_app(app, db)

    from .main import main_bp


    app.register_blueprint(main_bp)

    from . import models


    return app