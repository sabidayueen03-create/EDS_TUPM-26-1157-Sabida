import os
from pathlib import Path
from dotenv import load_dotenv
from flask import Flask, render_template, redirect, url_for, flash, send_from_directory, abort
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_wtf.csrf import CSRFProtect
from models import db, User
from forms import RegistrationForm, LoginForm, PipelineRunForm
from analysis import run_aut04_pipeline

try:
    from analysis.pipeline import get_dataset_preview_and_audit
except ImportError:
    get_dataset_preview_and_audit = None

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
KAGGLE_DATASET_FILENAME = "tesla_autonomous_driving_dataset.csv"


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-fallback-secret-change-in-env")

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    default_db_posix = (Path(app.instance_path) / "aut04_users.db").resolve().as_posix()

    raw_db_url = (os.environ.get("DATABASE_URL") or "").strip()
    if raw_db_url.startswith("sqlite:///"):
        db_uri = raw_db_url.replace("\\", "/")
    elif raw_db_url:
        db_uri = raw_db_url
    else:
        db_uri = f"sqlite:///{default_db_posix}"

    app.config["SQLALCHEMY_DATABASE_URI"] = db_uri
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    CSRFProtect(app)

    login_manager = LoginManager()
    login_manager.login_view = "login"
    login_manager.login_message = "Please sign in to access the protected AUT-04 research dashboard."
    login_manager.login_message_category = "warning"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id: str):
        return db.session.get(User, int(user_id))

    with app.app_context():
        db.create_all()

    @app.route("/")
    def home():
        return render_template("home.html")

    @app.route("/about")
    def about():
        return render_template("about.html")

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        form = RegistrationForm()
        if form.validate_on_submit():
            user = User(
                full_name=form.full_name.data.strip(),
                email=form.email.data.strip().lower(),
            )
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            flash("Registration successful! Please sign in with your new account.", "success")
            return redirect(url_for("login"))
        return render_template("auth/register.html", form=form)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        form = LoginForm()
        if form.validate_on_submit():
            email = form.email.data.strip().lower()
            user = User.query.filter_by(email=email).first()
            if user and user.check_password(form.password.data):
                login_user(user)
                flash(f"Welcome back, {user.full_name}.", "success")
                return redirect(url_for("dashboard"))
            flash("Invalid email or password.", "danger")
        return render_template("auth/login.html", form=form)

    @app.route("/logout", methods=["POST"])
    @login_required
    def logout():
        logout_user()
        return render_template("auth/logout_confirm.html")

    @app.route("/dashboard", methods=["GET", "POST"])
    @login_required
    def dashboard():
        run_form = PipelineRunForm()
        pipeline_error = None
        results = None

        try:
            results = run_aut04_pipeline(BASE_DIR, KAGGLE_DATASET_FILENAME)
            if run_form.validate_on_submit():
                flash("AUT-04 telemetry pipeline refreshed successfully.", "success")
                return redirect(url_for("dashboard"))
        except Exception as exc:
            pipeline_error = str(exc)

        return render_template(
            "dashboard.html",
            run_form=run_form,
            results=results,
            pipeline_error=pipeline_error,
        )

    @app.route("/dataset")
    @login_required
    def dataset():
        pipeline_error = None
        results = None
        preview_columns = []
        preview_rows = []
        audit_summary = []

        try:
            results = run_aut04_pipeline(BASE_DIR, KAGGLE_DATASET_FILENAME)
            if callable(get_dataset_preview_and_audit):
                csv_file = BASE_DIR / "data" / KAGGLE_DATASET_FILENAME
                pack = get_dataset_preview_and_audit(
                    csv_path=str(csv_file),
                    vehicle_filter="TESLA-2824",
                    limit=12,
                )
                preview_columns = pack.get("preview_columns", [])
                preview_rows = pack.get("preview_rows", [])
                audit_summary = pack.get("audit_summary", [])
        except Exception as exc:
            pipeline_error = str(exc)

        return render_template(
            "dataset.html",
            results=results,
            pipeline_error=pipeline_error,
            preview_columns=preview_columns,
            preview_rows=preview_rows,
            audit_summary=audit_summary,
        )

    @app.route("/protected-outputs/static/<filename>")
    @login_required
    def serve_static_output(filename: str):
        out_dir = BASE_DIR / "outputs" / "static"
        target = out_dir / filename
        if not target.exists() or target.parent != out_dir:
            abort(404)
        return send_from_directory(out_dir, filename)

    @app.route("/protected-outputs/animations/<filename>")
    @login_required
    def serve_animation_output(filename: str):
        out_dir = BASE_DIR / "outputs" / "animations"
        target = out_dir / filename
        if not target.exists() or target.parent != out_dir:
            abort(404)
        return send_from_directory(out_dir, filename)

    @app.errorhandler(404)
    def not_found(err):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(err):
        return render_template("errors/500.html"), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)