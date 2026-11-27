import os
import uuid
import re
import sqlite3
from contextlib import closing
from datetime import datetime, timezone

from flask import (
    Flask, render_template, request,
    session, redirect, url_for
)
from dotenv import load_dotenv
from flagsmith import Flagsmith
from flask_wtf.csrf import CSRFProtect, CSRFError
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ["FLASK_SECRET_KEY"]

# HireFlow Security Configuration
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv(
        "COOKIE_SECURE", "false"
    ).lower() == "true",
    MAX_CONTENT_LENGTH=1024 * 1024,
    WTF_CSRF_TIME_LIMIT=3600
)

csrf = CSRFProtect(app)

limiter = Limiter(
    get_remote_address,
    app=app,
    storage_uri="memory://",
    default_limits=[]
)



flagsmith = Flagsmith(
    environment_key=os.environ["FLAGSMITH_ENVIRONMENT_KEY"],
    enable_events=True
)

DATABASE = os.getenv("HIREFLOW_DATABASE", "hireflow.db")

JOBS = {
    "DEV-001": "Software Developer",
    "QA-002": "Software Test Engineer",
    "FE-003": "Frontend Developer",
    "GENERAL": "General Application"
}


def migrate_db():
    with closing(sqlite3.connect(DATABASE)) as conn, conn:
        columns = {
            row[1] for row in
            conn.execute("PRAGMA table_info(applications)")
        }

        new_columns = {
            "job_id": "TEXT",
            "job_title": "TEXT",
            "application_id": "TEXT",
            "status": "TEXT DEFAULT 'Submitted'"
        }

        for name, definition in new_columns.items():
            if name not in columns:
                conn.execute(
                    f"ALTER TABLE applications ADD COLUMN {name} {definition}"
                )

        conn.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_unique_application_reference
            ON applications(application_id)
        """)

        conn.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_unique_job_application
            ON applications(lower(trim(email)), job_id)
            WHERE job_id IS NOT NULL
        """)



def init_db():
    with closing(sqlite3.connect(DATABASE)) as conn, conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT,
                qualification TEXT,
                experience TEXT,
                skills TEXT NOT NULL,
                variant TEXT NOT NULL,
                submitted_at TEXT NOT NULL
            )
        """)


def get_user_id():
    if "user_id" not in session:
        session["user_id"] = str(uuid.uuid4())

    return session["user_id"]


def get_variant():
    user_id = get_user_id()

    flag = flagsmith.get_experiment_flag(
        "application_form_variant",
        identifier=user_id
    )

    if not flag.enabled:
        return "control"

    variant = flag.value

    if variant not in ("control", "short_form"):
        return "control"

    return variant


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/apply")
def apply():
    job_id = request.args.get("job", "GENERAL")

    if job_id not in JOBS:
        return render_error(404, "Job not found", "This job is unavailable.")

    try:
        variant = get_variant()
    except Exception:
        app.logger.exception("Flagsmith evaluation failed")
        return render_error(503, "Temporarily unavailable", "Please try again later.")

    session["variant"] = variant
    record_exposure(get_user_id(), variant)

    return render_template(
        "apply.html",
        variant=variant,
        job_id=job_id,
        job_title=JOBS[job_id]
    )


@app.route("/submit", methods=["POST"])
@limiter.limit("10 per minute")
def submit():
    variant = session.get("variant")

    if variant not in ("control", "short_form"):
        return redirect(url_for("apply"))

    user_id = get_user_id()

    job_id = request.form.get("job_id", "")

    if job_id not in JOBS:
        return render_error(400, "Invalid job selection", "Please select a valid job.")

    job_title = JOBS[job_id]

    full_name = request.form.get("full_name", "").strip()
    email = request.form.get("email", "").strip().lower()
    phone = request.form.get("phone", "").strip()
    qualification = request.form.get("qualification", "").strip()
    experience = request.form.get("experience", "").strip()
    skills = request.form.get("skills", "").strip()

    required = [full_name, email, skills]

    if variant == "control":
        required.extend([phone, qualification, experience])

    if not all(required):
        return render_error(400, "Missing information", "Please fill all required fields.")

    if len(full_name) > 100 or len(skills) > 1000:
        return render_error(400, "Input too long", "Please reduce the length of your input.")

    if len(email) > 254 or not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", email
    ):
        return render_error(400, "Invalid email address", "Please enter a valid email address.")

    if variant == "control":
        if not re.fullmatch(r"[0-9]{10}", phone):
            return render_error(400, "Invalid phone number", "Please enter a valid 10-digit phone number.")

        if qualification not in (
            "B.Tech", "B.E.", "B.Sc", "BCA",
            "MCA", "M.Tech", "Other"
        ):
            return render_error(400, "Invalid qualification", "Please select a valid qualification.")

        if experience not in (
            "Fresher", "0-1 Year",
            "1-3 Years", "3+ Years"
        ):
            return render_error(400, "Invalid experience", "Please select a valid experience level.")
    else:
        phone = qualification = experience = ""

    application_id = "HF-" + uuid.uuid4().hex.upper()

    try:
        with closing(sqlite3.connect(DATABASE)) as conn, conn:
            conn.execute("""
                INSERT INTO applications (
                    user_id, full_name, email, phone,
                    qualification, experience, skills,
                    variant, submitted_at,
                    job_id, job_title, application_id, status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id, full_name, email, phone,
                qualification, experience, skills,
                variant,
                datetime.now(timezone.utc).isoformat(),
                job_id, job_title, application_id, "Submitted"
            ))
    except sqlite3.IntegrityError:
        return render_error(409, "Application conflict", "An application may already exist for this email and job. Please check your previous submission.")

    session["last_application"] = {
        "application_id": application_id,
        "job_title": job_title,
        "status": "Submitted"
    }

    try:
        flagsmith.track_event(
            "application_submitted",
            identifier=user_id,
            metadata={"variant": variant, "job_id": job_id}
        )

        flagsmith.flush_events()

        app.logger.info(
            "Flagsmith conversion event processed: %s",
            variant
        )

    except Exception:
        app.logger.exception(
            "Flagsmith conversion tracking failed"
        )

    return redirect(url_for("success"))


@app.route("/success")
def success():
    application = session.get("last_application")

    if not application:
        return redirect(url_for("home"))

    return render_template(
        "success.html",
        application=application
    )



@app.route("/track", methods=["GET", "POST"])
@limiter.limit("20 per minute", methods=["POST"])
def track_application():
    result = None
    error = None

    if request.method == "POST":
        reference = request.form.get(
            "application_id", ""
        ).strip().upper()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        if not re.fullmatch(r"HF-[A-F0-9]{32}", reference):
            error = "Please enter a valid application reference ID."

        elif not email or len(email) > 254:
            error = "Please enter your registered email address."

        else:
            with closing(sqlite3.connect(DATABASE)) as conn, conn:
                conn.row_factory = sqlite3.Row

                row = conn.execute("""
                    SELECT application_id, job_title,
                           status, submitted_at
                    FROM applications
                    WHERE application_id = ?
                    AND lower(trim(email)) = ?
                """, (reference, email)).fetchone()

                if row:
                    result = dict(row)
                    result["submitted_at"] = (
                        result["submitted_at"][:10]
                    )
                else:
                    error = (
                        "No matching application found. "
                        "Please verify your reference ID and email."
                    )

    response = app.make_response(render_template(
        "track.html",
        result=result,
        error=error
    ))

    response.headers["Cache-Control"] = "no-store"
    return response


@app.route("/health")
def health():
    return {
        "application": "HireFlow",
        "status": "running"
    }



def init_exposure_db():
    with closing(sqlite3.connect(DATABASE)) as conn, conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS exposures (
                user_id TEXT PRIMARY KEY,
                variant TEXT NOT NULL,
                exposed_at TEXT NOT NULL
            )
        """)


def record_exposure(user_id, variant):
    with closing(sqlite3.connect(DATABASE)) as conn, conn:
        conn.execute("""
            INSERT OR IGNORE INTO exposures
            (user_id, variant, exposed_at)
            VALUES (?, ?, ?)
        """, (
            user_id,
            variant,
            datetime.now(timezone.utc).isoformat()
        ))


@app.route("/analytics")
def analytics():
    stats = {}

    with closing(sqlite3.connect(DATABASE)) as conn, conn:
        for variant in ("control", "short_form"):
            visitors = conn.execute("""
                SELECT COUNT(*)
                FROM exposures
                WHERE variant = ?
            """, (variant,)).fetchone()[0]

            submissions = conn.execute("""
                SELECT COUNT(DISTINCT a.user_id)
                FROM applications a
                JOIN exposures e
                    ON a.user_id = e.user_id
                    AND a.variant = e.variant
                WHERE e.variant = ?
                    AND a.submitted_at >= e.exposed_at
            """, (variant,)).fetchone()[0]

            rate = (
                round(submissions / visitors * 100, 2)
                if visitors else None
            )

            stats[variant] = {
                "visitors": visitors,
                "submissions": submissions,
                "rate": rate
            }

    control = stats["control"]["rate"]
    short = stats["short_form"]["rate"]

    uplift = None

    if control is not None and control > 0 and short is not None:
        uplift = round((short - control) / control * 100, 2)

    total_visitors = sum(
        v["visitors"] for v in stats.values()
    )

    total_submissions = sum(
        v["submissions"] for v in stats.values()
    )

    overall_rate = (
        round(total_submissions / total_visitors * 100, 2)
        if total_visitors else None
    )

    return render_template(
        "analytics.html",
        stats=stats,
        uplift=uplift,
        total_visitors=total_visitors,
        total_submissions=total_submissions,
        overall_rate=overall_rate
    )


init_db()
migrate_db()
init_exposure_db()


def render_error(code, title, message):
    return render_template(
        "error.html",
        code=code,
        title=title,
        message=message
    ), code


@app.errorhandler(404)
def page_not_found(error):
    return render_error(
        404,
        "Page not found",
        "The requested page or job could not be found."
    )


@app.errorhandler(405)
def method_not_allowed(error):
    return render_error(
        405,
        "Request not allowed",
        "Please use the correct application page."
    )


@app.errorhandler(500)
def internal_server_error(error):
    return render_error(
        500,
        "Something went wrong",
        "We could not process your request. Please try again later."
    )




@app.after_request
def security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = (
        "camera=(), microphone=(), geolocation=()"
    )

    if request.endpoint in ("apply", "success", "track_application"):
        response.headers["Cache-Control"] = "no-store"

    return response


@app.errorhandler(CSRFError)
def csrf_error(error):
    return render_error(
        400,
        "Security verification failed",
        "Please refresh the page and try again."
    )


@app.errorhandler(429)
def rate_limit_error(error):
    return render_error(
        429,
        "Too many requests",
        "Please wait a minute before trying again."
    )


@app.errorhandler(413)
def request_too_large(error):
    return render_error(
        413,
        "Request too large",
        "Please reduce the size of your submission."
    )


if __name__ == "__main__":
    try:
        app.run(debug=True, use_reloader=False)
    finally:
        flagsmith.close()
