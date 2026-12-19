
import os
import ssl

import pymysql
from dotenv import load_dotenv
from flask import Flask, jsonify, request

# Load local environment configuration.
# On AWS, systemd supplies environment variables through EnvironmentFile.
load_dotenv()

app = Flask(__name__)

# ============================================================
# DATABASE CONFIGURATION
# ============================================================

DB_HOST = os.environ.get("DB_HOST")
DB_PORT = int(os.environ.get("DB_PORT", "3306"))
DB_NAME = os.environ.get("DB_NAME")
DB_USER = os.environ.get("DB_USER")
DB_PASSWORD = os.environ.get("DB_PASSWORD")

DB_SSL_CA = os.environ.get(
    "DB_SSL_CA",
    "/etc/ssl/certs/rds-global-bundle.pem"
)


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_db_connection():
    """
    Create a TLS-verified connection to Amazon RDS MySQL.
    """

    required = [
        DB_HOST,
        DB_NAME,
        DB_USER,
        DB_PASSWORD
    ]

    if not all(required):
        raise RuntimeError(
            "Database configuration is incomplete."
        )

    ssl_context = ssl.create_default_context(
        cafile=DB_SSL_CA
    )

    connection = pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        ssl=ssl_context,
        connect_timeout=10,
        read_timeout=15,
        write_timeout=15,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor
    )

    return connection


# ============================================================
# ROUTE 1: APPLICATION INFORMATION
# ============================================================

@app.route("/", methods=["GET"])
def home():
    """
    Return application information.
    """

    return jsonify({
        "project": "GUVI HCL AWS Three-Tier Architecture",
        "application": "Flask Backend",
        "tier": "Application Tier",
        "status": "Running",
        "version": "2.0"
    }), 200


# ============================================================
# ROUTE 2: APPLICATION HEALTH CHECK
# ============================================================

@app.route("/health", methods=["GET"])
def health():
    """
    Check whether the Flask application is running.
    """

    return jsonify({
        "service": "guvi-three-tier-backend",
        "status": "healthy"
    }), 200


# ============================================================
# ROUTE 3: DATABASE READINESS CHECK
# ============================================================

@app.route("/ready", methods=["GET"])
def ready():
    """
    Check application readiness and RDS connectivity.
    """

    connection = None

    try:
        connection = get_db_connection()

        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()

        return jsonify({
            "database": "connected",
            "status": "ready",
            "tls": "enabled"
        }), 200

    except Exception:
        app.logger.exception(
            "Database readiness check failed."
        )

        return jsonify({
            "database": "unavailable",
            "status": "not_ready"
        }), 503

    finally:
        if connection:
            connection.close()


# ============================================================
# ROUTE 4: SUBMIT FEEDBACK
# ============================================================

@app.route("/submit", methods=["POST"])
def submit_feedback():
    """
    Validate feedback and insert it into Amazon RDS MySQL.
    """

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "A valid JSON request body is required."
        }), 400

    name = data.get("name")
    email = data.get("email")
    feedback = data.get("feedback")

    # Validate input data types.
    if not all(
        isinstance(value, str)
        for value in (name, email, feedback)
    ):
        return jsonify({
            "error": "Name, email and feedback must be strings."
        }), 400

    # Remove unnecessary whitespace.
    name = name.strip()
    email = email.strip()
    feedback = feedback.strip()

    # Validate mandatory fields.
    if not name or not email or not feedback:
        return jsonify({
            "error": "All fields are required."
        }), 400

    # Validate field lengths.
    if len(name) > 100 or len(email) > 254:
        return jsonify({
            "error": "Name or email exceeds the allowed length."
        }), 400

    connection = None

    try:
        connection = get_db_connection()

        with connection.cursor() as cursor:

            sql = """
                INSERT INTO feedback
                    (name, email, feedback)
                VALUES
                    (%s, %s, %s)
            """

            # Parameterized query prevents SQL injection.
            cursor.execute(
                sql,
                (name, email, feedback)
            )

            feedback_id = cursor.lastrowid

        connection.commit()

        return jsonify({
            "message": "Feedback submitted successfully.",
            "id": feedback_id
        }), 201

    except Exception:
        if connection:
            connection.rollback()

        app.logger.exception(
            "Feedback submission failed."
        )

        return jsonify({
            "error": "Unable to submit feedback."
        }), 500

    finally:
        if connection:
            connection.close()


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
