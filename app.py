"""Mini API REST de gestion de tâches : l'appli sur laquelle Jenkins va travailler."""
from flask import Flask, jsonify, request

app = Flask(__name__)

tasks = []
next_id = 1


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/tasks")
def list_tasks():
    return jsonify(tasks)


@app.post("/tasks")
def create_task():
    global next_id
    data = request.get_json(silent=True) or {}
    title = data.get("title", "").strip()
    if not title:
        return jsonify(error="Le champ 'title' est obligatoire"), 400
    task = {"id": next_id, "title": title, "done": False}
    next_id += 1
    tasks.append(task)
    return jsonify(task), 201


@app.put("/tasks/<int:task_id>/done")
def complete_task(task_id):
    for task in tasks:
        if task["id"] == task_id:
            task["done"] = True
            return jsonify(task)
    return jsonify(error="Tâche introuvable"), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
