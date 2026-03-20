from flask import Blueprint, render_template, request, jsonify, send_file
from ..services.etl_service import ETLService
import io
import json

etl_bp = Blueprint("etl", __name__)
etl_service = ETLService()


@etl_bp.route("/")
def index():
    return render_template("index.html")


@etl_bp.route("/api/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400
    try:
        result = etl_service.extract(file)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@etl_bp.route("/api/transform", methods=["POST"])
def transform():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    try:
        result = etl_service.transform(data)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@etl_bp.route("/api/load", methods=["POST"])
def load():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    try:
        output, filename = etl_service.load(data)
        return send_file(
            io.BytesIO(output),
            mimetype="text/csv",
            as_attachment=True,
            download_name=filename,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@etl_bp.route("/api/pipeline", methods=["POST"])
def pipeline():
    """Run the full ETL pipeline in one request."""
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400
    file = request.files["file"]
    operations = request.form.get("operations", "[]")
    try:
        ops = json.loads(operations)
        extracted = etl_service.extract(file)
        transformed = etl_service.transform(
            {"records": extracted["records"], "operations": ops}
        )
        output, filename = etl_service.load(transformed)
        return send_file(
            io.BytesIO(output),
            mimetype="text/csv",
            as_attachment=True,
            download_name=filename,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500
