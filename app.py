import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from parser import parse_resume

load_dotenv()
app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-this-in-production")
database_url = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/resume_parser")
if database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)
app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = os.path.join(app.root_path, "uploads")
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024
ALLOWED_EXTENSIONS = {"pdf", "docx"}

db = SQLAlchemy(app)

class Candidate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(200), nullable=False, default="Not detected")
    email = db.Column(db.String(255), index=True)
    phone = db.Column(db.String(50))
    skills = db.Column(db.Text)
    education = db.Column(db.Text)
    experience = db.Column(db.Text)
    resume_filename = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    def skill_list(self):
        return [s.strip() for s in (self.skills or "").split(",") if s.strip()]

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/")
def index():
    query = request.args.get("q", "").strip()
    candidates_query = Candidate.query
    if query:
        term = f"%{query}%"
        candidates_query = candidates_query.filter(
            db.or_(Candidate.full_name.ilike(term), Candidate.email.ilike(term),
                   Candidate.skills.ilike(term), Candidate.education.ilike(term))
        )
    candidates = candidates_query.order_by(Candidate.created_at.desc()).all()
    total = Candidate.query.count()
    skill_count = sum(len(c.skill_list()) for c in Candidate.query.all())
    return render_template("dashboard.html", candidates=candidates, total=total,
                           skill_count=skill_count, query=query)

@app.route("/upload", methods=["POST"])
def upload():
    file = request.files.get("resume")
    if not file or not file.filename:
        flash("Choose a PDF or DOCX resume first.", "error")
        return redirect(url_for("index"))
    if not allowed_file(file.filename):
        flash("Only PDF and DOCX files are supported.", "error")
        return redirect(url_for("index"))

    safe_name = secure_filename(file.filename)
    stored_name = f"{os.urandom(6).hex()}_{safe_name}"
    path = os.path.join(app.config["UPLOAD_FOLDER"], stored_name)
    file.save(path)
    try:
        data = parse_resume(path, safe_name)
        candidate = Candidate(
            full_name=data.get("full_name") or "Not detected",
            email=data.get("email"),
            phone=data.get("phone"),
            skills=", ".join(data.get("skills", [])),
            education=data.get("education"),
            experience=data.get("experience"),
            resume_filename=safe_name
        )
        db.session.add(candidate)
        db.session.commit()
        flash(f"Resume parsed and saved for {candidate.full_name}.", "success")
    except Exception as exc:
        db.session.rollback()
        if os.path.exists(path):
            os.remove(path)
        flash(f"Could not parse this resume: {exc}", "error")
    return redirect(url_for("index"))

@app.route("/candidate/<int:candidate_id>")
def candidate_detail(candidate_id):
    candidate = Candidate.query.get_or_404(candidate_id)
    return render_template("candidate.html", candidate=candidate)

@app.route("/candidate/<int:candidate_id>/delete", methods=["POST"])
def delete_candidate(candidate_id):
    candidate = Candidate.query.get_or_404(candidate_id)
    db.session.delete(candidate)
    db.session.commit()
    flash("Candidate record deleted.", "success")
    return redirect(url_for("index"))

@app.errorhandler(413)
def too_large(_error):
    flash("File is too large. Maximum upload size is 10 MB.", "error")
    return redirect(url_for("index"))

@app.cli.command("init-db")
def init_db():
    """Create database tables."""
    db.create_all()
    print("Database tables created.")

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=os.getenv("FLASK_DEBUG", "false").lower() == "true")
