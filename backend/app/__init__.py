from flask import Flask
from flask_cors import CORS
from flasgger import Swagger

from app.blueprints.tasks import tasks_bp


def create_app():
    app = Flask(__name__)
    CORS(app)

    Swagger(
        app,
        template={
            "swagger": "2.0",
            "info": {
                "title": "FocusBoard API",
                "description": "API para organizar tarefas simples de foco diario.",
                "version": "1.0.0",
            },
            "basePath": "/",
        },
    )

    app.register_blueprint(tasks_bp)

    return app

