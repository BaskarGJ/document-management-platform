from flask import Flask, request, render_template_string, jsonify
from pathlib import Path

app = Flask(__name__)

UPLOAD_FOLDER = Path("uploads")
UPLOAD_FOLDER.mkdir(exist_ok=True)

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
"""

@app.route("/")
def home():
    files = [f.name for f in UPLOAD_FOLDER.iterdir() if f.is_file()]

    total_documents = len(files)

    return render_template_string(
        HTML + "<h3>Total Documents: {{ total }}</h3>",
        files=files,
        total=total_documents
    )

@app.route("/upload", methods=["POST"])
def upload():
    document = request.files.get("document")

    if not document or not document.filename:
        return "No document selected", 400

    filename = Path(document.filename).name
    document.save(UPLOAD_FOLDER / filename)

    return "Document uploaded successfully! <a href='/'>Go back</a>"

@app.route("/health")
def health():
    return jsonify(status="healthy")

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)