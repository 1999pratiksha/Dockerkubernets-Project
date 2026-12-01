from flask import Flask
import os

app = Flask(__name__)

APP_NAME = os.getenv("APP_NAME", "Employee App")
ENVIRONMENT = os.getenv("ENVIRONMENT", "DEV")

DB_USERNAME = os.getenv("DB_USERNAME", "unknown")

@app.route("/")
def home():

    return f"""
    <h1>Welcome to Employee Management Application</h1>

    <p>Application: {APP_NAME}</p>
    <p>Environment: {ENVIRONMENT}</p>
    <p>Database Username: {DB_USERNAME}</p>
    """

@app.route("/health")
def health():
    return "Application is healthy!", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
