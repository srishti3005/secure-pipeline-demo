"""
Intentionally Vulnerable Demo App
----------------------------------
This is a SMALL, INTENTIONALLY INSECURE Flask app built purely to demonstrate
how automated SAST/dependency scanning catches real vulnerability classes
in a CI/CD pipeline.

DO NOT deploy this anywhere. It exists only to be scanned by Semgrep/Trivy
as part of this portfolio project.

Vulnerability classes deliberately included (mapped to OWASP Top 10):
    1. SQL Injection            -> A03:2021 Injection
    2. Hardcoded secret         -> A02:2021 Cryptographic Failures
    3. Insecure deserialization -> A08:2021 Software & Data Integrity Failures
    4. Command Injection        -> A03:2021 Injection
    5. Debug mode enabled       -> A05:2021 Security Misconfiguration
"""

import sqlite3
import pickle
import subprocess
from flask import Flask, request

app = Flask(__name__)

# --- VULN 2: Hardcoded secret (A02:2021) ---
API_SECRET_KEY = "sk_live_51H8xJ2eZvKYlo2C9example_hardcoded_secret"


def get_db_connection():
    conn = sqlite3.connect("demo.db")
    return conn


@app.route("/user")
def get_user():
    """VULN 1: SQL Injection (A03:2021)
    User input is concatenated directly into the SQL query instead of
    using parameterized queries.
    """
    user_id = request.args.get("id")
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM users WHERE id = '" + user_id + "'"  # nosec-demo
    cursor.execute(query)
    result = cursor.fetchall()
    return {"user": result}


@app.route("/load", methods=["POST"])
def load_session():
    """VULN 3: Insecure Deserialization (A08:2021)
    pickle.loads() on untrusted user input allows arbitrary code execution.
    """
    data = request.data
    session_obj = pickle.loads(data)  # nosec-demo
    return {"status": "loaded", "session": str(session_obj)}


@app.route("/ping")
def ping_host():
    """VULN 4: Command Injection (A03:2021)
    User-controlled input passed directly to a shell command.
    """
    host = request.args.get("host", "127.0.0.1")
    result = subprocess.run(f"ping -c 1 {host}", shell=True, capture_output=True)  # nosec-demo
    return {"output": result.stdout.decode()}


if __name__ == "__main__":
    # VULN 5: Debug mode enabled in what looks like a prod entrypoint (A05:2021)
    app.run(debug=True, host="0.0.0.0")
