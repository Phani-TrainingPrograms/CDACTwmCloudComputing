import os
import time

import mysql.connector
from flask import Flask, jsonify, request
from mysql.connector import Error
from flask_cors import CORS

app = Flask(__name__)

cors_origins = [origin.strip() for origin in os.getenv("CORS_ORIGINS", "*").split(",") if origin.strip()]
CORS(app, resources={r"/*": {"origins": cors_origins}})

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "taskmanager")
DB_USER = os.getenv("DB_USER", "appuser")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")


def get_connection():
    return mysql.connector.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        connection_timeout=5,
    )


def initialize_database():
    """Wait for MySQL and create the application table if it is missing."""
    last_error = None
    for attempt in range(30):
        connection = None
        cursor = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(
                """CREATE TABLE IF NOT EXISTS tasks (
                    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
                    title VARCHAR(255) NOT NULL,
                    description TEXT,
                    is_completed BOOLEAN NOT NULL DEFAULT FALSE,
                    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                )"""
            )
            connection.commit()
            app.logger.info("Database schema is ready")
            return
        except Error as exc:
            last_error = exc
            app.logger.warning("Waiting for MySQL (%s/30): %s", attempt + 1, exc)
            time.sleep(2)
        finally:
            if cursor is not None:
                cursor.close()
            if connection is not None and connection.is_connected():
                connection.close()
    raise last_error


# Gunicorn imports this module, so initialize here rather than in __main__.
initialize_database()


def query_with_retry(sql, params=None, fetchone=False, fetchall=False, commit=False):
    """Retry briefly while MySQL is starting, then execute one operation."""
    last_error = None

    for attempt in range(10):
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.execute(sql, params or ())

            result = None
            if fetchone:
                result = cursor.fetchone()
            elif fetchall:
                result = cursor.fetchall()

            if commit:
                connection.commit()

            cursor.close()
            connection.close()
            return result

        except Error as exc:
            last_error = exc
            time.sleep(2)

    raise last_error


@app.get("/health")
def health():
    return {"status": "healthy"}, 200


@app.get("/tasks")
def get_tasks():
    try:
        rows = query_with_retry(
            "SELECT id, title, description, is_completed, created_at "
            "FROM tasks ORDER BY id DESC",
            fetchall=True,
        )
        return jsonify(rows), 200
    except Error:
        app.logger.exception("Unable to retrieve tasks")
        return jsonify({"error": str(Error)}), 500


@app.get("/tasks/<int:task_id>")
def get_task(task_id):
    try:
        row = query_with_retry(
            "SELECT id, title, description, is_completed, created_at "
            "FROM tasks WHERE id = %s",
            (task_id,),
            fetchone=True,
        )
        if row is None:
            return jsonify({"error": "Task not found"}), 404
        return jsonify(row), 200
    except Error:
        app.logger.exception("Unable to retrieve task")
        return jsonify({"error": "Database operation failed"}), 500


@app.post("/tasks")
def create_task():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    description = (data.get("description") or "").strip()

    if not title:
        return jsonify({"error": "Title is required"}), 400

    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO tasks (title, description) VALUES (%s, %s)",
            (title, description),
        )
        connection.commit()
        task_id = cursor.lastrowid
        cursor.close()
        connection.close()
        return jsonify({"id": task_id, "title": title, "description": description}), 201
    except Error:
        app.logger.exception("Unable to create task")
        return jsonify({"error": "Database operation failed"}), 500


@app.put("/tasks/<int:task_id>")
def update_task(task_id):
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    description = (data.get("description") or "").strip()
    is_completed = bool(data.get("is_completed", False))

    if not title:
        return jsonify({"error": "Title is required"}), 400

    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "UPDATE tasks SET title = %s, description = %s, is_completed = %s "
            "WHERE id = %s",
            (title, description, is_completed, task_id),
        )
        connection.commit()
        affected = cursor.rowcount
        cursor.close()
        connection.close()

        if affected == 0:
            return jsonify({"error": "Task not found or no values changed"}), 404

        return jsonify({"message": "Task updated"}), 200
    except Error:
        app.logger.exception("Unable to update task")
        return jsonify({"error": "Database operation failed"}), 500


@app.delete("/tasks/<int:task_id>")
def delete_task(task_id):
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
        connection.commit()
        affected = cursor.rowcount
        cursor.close()
        connection.close()

        if affected == 0:
            return jsonify({"error": "Task not found"}), 404

        return jsonify({"message": "Task deleted"}), 200
    except Error:
        app.logger.exception("Unable to delete task")
        return jsonify({"error": "Database operation failed"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
