import json
import os
from flask import Flask, request, jsonify, render_template,url_for, redirect
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

MONGO_URI = os.getenv("MONGO_URI")
client = MongoClient(MONGO_URI , serverSelectionTimeoutMS=5000)
db = client["assignment_db"]
collection = db["submissions"]

try:
    client.admin.command("ping")
    print("Connected to MongoDB Atlas!")
except Exception as e:
    print(f"MongoDB connection failed: {e}")


# Task 1 : JSON API Route
@app.route('/api', methods=['GET'])
def get_data():
    try:
        with open("data.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        return jsonify(data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# Task 2 : Form Submission Route
@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()

        if not name or not email:
            return render_template("form.html", error="Name and Email are required.")

        try:
            collection.insert_one({"name": name, "email": email})
            return redirect(url_for("success"))
        except Exception as e:
            return render_template("form.html", error=f"Database error: {e}")

    # Runs on normal GET load with no error
    return render_template("form.html")


@app.route('/success', methods=['GET'])
def success():
    return render_template("success.html")


# Show all saved users
@app.route('/users', methods=['GET'])
def show_users():
    try:
        users = list(collection.find({}, {"_id": 0}))
        return render_template("users.html", users=users)
    except Exception as e:
        return render_template("users.html", users=[], error=f"Database error: {e}")


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)