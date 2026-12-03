import os
import boto3
from flask import Flask, request, render_template_string, jsonify
from pathlib import Path
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # 20 MB
ALLOWED_EXTENSIONS = {"pdf", "docx", "xlsx"}


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )

S3_BUCKET = os.environ.get(
    "S3_BUCKET",
    "document-management-platform-baskar-2026"
)
AWS_REGION = os.environ.get("AWS_REGION", "ap-south-1")

s3 = boto3.client("s3", region_name=AWS_REGION)

HTML = """
<h1>Document Management Platform</h1>

<form method="POST" action="/upload" enctype="multipart/form-data">
    <input type="file" name="document" required>
    <button type="submit">Upload Document</button>
</form>

<h2>Uploaded Documents</h2>
<ul>
{% for file in files %}
    <li>{{ file }}</li>
{% endfor %}
</ul>

<h3>Total Documents: {{ total }}</h3>
"""

@app.route("/")
def home():
    response = s3.list_objects_v2(Bucket=S3_BUCKET)

    files = [
        obj["Key"]
        for obj in response.get("Contents", [])
    ]

    return render_template_string(
        HTML,
        files=files,
        total=len(files)
    )

@app.route("/upload", methods=["POST"])
def upload():
    document = request.files.get("document")

    if not document or not document.filename:
        return "No document selected", 400

    filename = secure_filename(document.filename)

    if not filename:
        return "Invalid filename", 400

    if not allowed_file(filename):
        return "File type not allowed. Upload PDF, DOCX, or XLSX only.", 400

    try:
        s3.upload_fileobj(document, S3_BUCKET, filename)
        return "Document uploaded to S3 successfully! <a href='/'>Go back</a>"
    except Exception:
        app.logger.exception("Document upload failed")
        return "Document upload failed. Please try again.", 500
@app.route("/health")
def health():
    return jsonify(status="healthy")

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
