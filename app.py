import sys

sys.dont_write_bytecode = True

from pathlib import Path

from flask import Flask, jsonify, render_template, request
from werkzeug.utils import secure_filename

from upload_N_validate import validate_and_identify_file
from API_GEMINI import evaluate_pdf, evaluate_word

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():
    uploaded_file = request.files.get("file")
    if uploaded_file is None:
        return jsonify(error="Please choose a resume file."), 400
    job_description = request.form.get("job_description", "").strip()
    if not job_description:
        return jsonify(error="Please paste the job description."), 400

    try:
        content = uploaded_file.read(app.config["MAX_CONTENT_LENGTH"] + 1)
        if len(content) > app.config["MAX_CONTENT_LENGTH"]:
            return jsonify(error="The file exceeds the 10 MB upload limit."), 413

        file_info = validate_and_identify_file(
            filename=uploaded_file.filename,
            content=content,
            content_type=uploaded_file.mimetype,
        )
        if not file_info["is_pdf"]:
            if not file_info["is_word"] or Path(uploaded_file.filename or "").suffix.lower() != ".docx":
                return jsonify(error="Resume evaluation supports PDF and .docx files only."), 415

        safe_name = secure_filename(uploaded_file.filename or "")
        if not safe_name:
            return jsonify(error="The uploaded filename is invalid."), 400

        uploaded_file.seek(0)

        if file_info["is_pdf"]:
            final_results = evaluate_pdf(uploaded_file, job_description)
        else:
            final_results = evaluate_word(uploaded_file, job_description)
 
        return jsonify(
            message="Resume validated and evaluated successfully.",
            filename=safe_name,
            file_type=file_info["file_type"],
            size_bytes=len(content),
            final_results=final_results,
        )
    except (TypeError, ValueError) as exc:
        return jsonify(error=str(exc)), 400
    except RuntimeError as exc:
        app.logger.exception("Resume evaluation failed")
        return jsonify(error=str(exc)), 502
    except OSError as exc:
        app.logger.exception("Failed to process uploaded resume")
        return jsonify(error=f"Failed to process the uploaded file: {exc}"), 500


@app.errorhandler(413)
def request_too_large(_error):
    return jsonify(error="The file exceeds the 10 MB upload limit."), 413


if __name__ == "__main__":
    app.run(debug=True)
