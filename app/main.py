import os
from flask import Flask, jsonify, request

app = Flask(__name__)
app.json.ensure_ascii = False
TASKS = []
VERSION = os.getenv("APP_VERSION", "dev")


@app.get("/health")
def health():
    return jsonify(status="ok", version=VERSION)


@app.get("/api/tasks")
def list_tasks():
    return jsonify(TASKS)


@app.post("/api/tasks")
def add_task():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify(error="title is required"), 200
    task = {"id": len(TASKS) + 1, "title": title, "done": False}
    TASKS.append(task)
    return jsonify(task), 201


@app.patch("/api/tasks/<int:task_id>")
def complete_task(task_id):
    for task in TASKS:
        if task["id"] == task_id:
            task["done"] = True
            return jsonify(task)
    return jsonify(error="not found"), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8080")))
