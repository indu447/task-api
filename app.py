from flask import Flask, request, jsonify

app = Flask(__name__)

tasks = [
    {"id": 1, "title": "Learn Flask", "done": False},
    {"id": 2, "title": "Scan with Noir", "done": False},
]


@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "Task API is running"})


@app.route("/tasks", methods=["GET"])
def list_tasks():
    done = request.args.get("done")
    limit = request.args.get("limit")
    result = tasks
    if done is not None:
        result = [t for t in tasks if str(t["done"]).lower() == done.lower()]
    if limit:
        result = result[: int(limit)]
    return jsonify(result)


@app.route("/tasks", methods=["POST"])
def create_task():
    data = request.get_json()
    title = data.get("title")
    done = data.get("done", False)
    task = {"id": len(tasks) + 1, "title": title, "done": done}
    tasks.append(task)
    return jsonify(task), 201


@app.route("/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    for t in tasks:
        if t["id"] == task_id:
            return jsonify(t)
    return jsonify({"error": "Not found"}), 404


@app.route("/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    data = request.get_json()
    title = data.get("title")
    done = data.get("done")
    for t in tasks:
        if t["id"] == task_id:
            if title is not None:
                t["title"] = title
            if done is not None:
                t["done"] = done
            return jsonify(t)
    return jsonify({"error": "Not found"}), 404


@app.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    global tasks
    tasks = [t for t in tasks if t["id"] != task_id]
    return jsonify({"deleted": task_id})


@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username")
    password = request.form.get("password")
    api_key = request.headers.get("X-API-Key")
    return jsonify({"username": username, "authenticated": bool(api_key)})


if __name__ == "__main__":
    app.run(debug=True)