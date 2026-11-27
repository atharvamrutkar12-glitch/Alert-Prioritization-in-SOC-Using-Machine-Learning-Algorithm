from flask import Blueprint, jsonify
from ml.evaluate import evaluate

evaluation_bp = Blueprint("evaluation", __name__)


@evaluation_bp.route("/evaluation", methods=["GET"])
def get_evaluation():
    results = evaluate()
    return jsonify(results)
