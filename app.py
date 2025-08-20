from flask import Flask, request, redirect, url_for
from flask_restful import Api, Resource
from models import db, Task

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///todo.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
api = Api(app)

with app.app_context():
    db.create_all()

@app.route("/")
def home():
    return redirect(url_for("tasks"))

class TaskListResource(Resource):
    def get(self):
        tasks = Task.query.all()
        return [task.to_dict() for task in tasks], 200

    def post(self):
        data = request.get_json()

        if not data or not data.get("title"):
            return {"error": "Task title is required"}, 400

        new_task = Task(title=data["title"], status=False)
        db.session.add(new_task)
        db.session.commit()
        return new_task.to_dict(), 201

class TaskResource(Resource):
    def get(self, id):
        task = Task.query.get_or_404(id)
        return task.to_dict(), 200

    def put(self, id):
        task = Task.query.get_or_404(id)
        data = request.get_json()

        if "title" in data:
            task.title = data["title"]
        if "status" in data:
            task.status = bool(data["status"])
        db.session.commit()
        return task.to_dict(), 200

    def delete(self, id):
        task = Task.query.get_or_404(id)
        db.session.delete(task)
        db.session.commit()
        return {"message": "Task deleted"}, 200

api.add_resource(TaskListResource, "/tasks", endpoint="tasks")
api.add_resource(TaskResource, "/tasks/<int:id>", endpoint="task")

if __name__ == "__main__":
    app.run(debug=True)
