from flask_cors import CORS
from flask import Flask, jsonify

from backend.routes.health import health_bp
from backend.routes.ingest import ingest_bp
from backend.routes.alerts import alerts_bp
from backend.routes.features import features_bp
from backend.routes.predict import predict_bp
from backend.routes.evaluation import evaluation_bp
from backend.routes.top_sources import top_sources_bp
from backend.routes.grouping import grouping_bp
from backend.routes.feedback import feedback_bp
from backend.routes.feedback_stats import feedback_stats_bp
from backend.routes.feedback_metrics import feedback_metrics_bp
from backend.routes.export_csv import export_bp

from backend.database import init_db


def create_app():
    app = Flask(__name__)
    CORS(app)

    init_db()

    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(ingest_bp, url_prefix="/api")
    app.register_blueprint(alerts_bp, url_prefix="/api")
    app.register_blueprint(features_bp, url_prefix="/api")
    app.register_blueprint(predict_bp, url_prefix="/api")
    app.register_blueprint(evaluation_bp, url_prefix="/api")
    app.register_blueprint(top_sources_bp, url_prefix="/api")
    app.register_blueprint(grouping_bp, url_prefix="/api")
    app.register_blueprint(feedback_bp, url_prefix="/api")
    app.register_blueprint(feedback_stats_bp, url_prefix="/api")
    app.register_blueprint(feedback_metrics_bp, url_prefix="/api")
    app.register_blueprint(export_bp, url_prefix="/api")


    @app.route("/")
    def home():
        return jsonify({
            "project": "IntelliTriage",
            "message": "API is running"
        })

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
