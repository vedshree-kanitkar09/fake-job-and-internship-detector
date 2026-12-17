import os, joblib
from datetime import datetime
from functools import wraps
from bson import ObjectId
from flask import Flask, render_template, request, redirect, url_for, session, flash
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
import config
from indicators import find_indicators

app = Flask(__name__)
app.secret_key = config.SECRET_KEY
db = MongoClient(config.MONGO_URI)[config.DB_NAME]
users, history = db["users"], db["analysis_history"]
users.create_index("email", unique=True)

if not os.path.exists(config.MODEL_PATH):
    import train_model; train_model.main()
model = joblib.load(config.MODEL_PATH)

def login_required(f):
    @wraps(f)
    def wrap(*a, **k):
        if "user_id" not in session:
            flash("Please log in first.", "error"); return redirect(url_for("login"))
        return f(*a, **k)
    return wrap

@app.route("/")
def home():
    return redirect(url_for("dashboard") if "user_id" in session else url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip(); email = request.form["email"].strip().lower(); pw = request.form["password"]
        if len(pw) < 6:
            flash("Password must be at least 6 characters.", "error")
        elif users.find_one({"email": email}):
            flash("Email already registered.", "error")
        else:
            users.insert_one({"name": name, "email": email, "password": generate_password_hash(pw), "created_at": datetime.utcnow()})
            flash("Registration successful. Please log in.", "success"); return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = users.find_one({"email": request.form["email"].strip().lower()})
        if u and check_password_hash(u["password"], request.form["password"]):
            session["user_id"] = str(u["_id"]); session["name"] = u["name"]
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear(); return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    q = {"user_id": session["user_id"]}
    total = history.count_documents(q); fake = history.count_documents({**q, "label": "Potentially Fraudulent"})
    recent = list(history.find(q).sort("created_at", -1).limit(5))
    return render_template("dashboard.html", total=total, fake=fake, genuine=total - fake, recent=recent)

@app.route("/analyze", methods=["GET", "POST"])
@login_required
def analyze():
    if request.method == "POST":
        f = {k: request.form.get(k, "").strip() for k in ["title", "company", "salary", "job_type", "description", "requirements"]}
        text = " ".join([f["title"], f["company"], f["description"], f["requirements"], f["salary"]]).lower()
        prob = float(model.predict_proba([text])[0][1])
        inds = find_indicators(f["description"] + " " + f["requirements"], f["company"], f["salary"])
        risk = min(1.0, prob * 0.7 + min(len(inds), 5) * 0.06)
        label = "Potentially Fraudulent" if risk >= 0.5 else "Likely Genuine"
        level = "High" if risk >= 0.7 else "Medium" if risk >= 0.4 else "Low"
        rec = {**f, "user_id": session["user_id"], "ml_probability": round(prob * 100, 1), "risk_score": round(risk * 100, 1),
               "label": label, "risk_level": level, "indicators": inds, "created_at": datetime.utcnow()}
        rid = history.insert_one(rec).inserted_id
        return redirect(url_for("result", rid=str(rid)))
    return render_template("analyze.html")

@app.route("/result/<rid>")
@login_required
def result(rid):
    r = history.find_one({"_id": ObjectId(rid), "user_id": session["user_id"]})
    if not r: return redirect(url_for("history_page"))
    return render_template("result.html", r=r)

@app.route("/history")
@login_required
def history_page():
    return render_template("history.html", records=list(history.find({"user_id": session["user_id"]}).sort("created_at", -1)))

@app.route("/history/delete/<rid>", methods=["POST"])
@login_required
def delete_record(rid):
    history.delete_one({"_id": ObjectId(rid), "user_id": session["user_id"]})
    flash("Record deleted.", "success"); return redirect(url_for("history_page"))

@app.route("/account", methods=["GET", "POST"])
@login_required
def account():
    u = users.find_one({"_id": ObjectId(session["user_id"])})
    if request.method == "POST":
        if request.form.get("action") == "update":
            users.update_one({"_id": u["_id"]}, {"$set": {"name": request.form["name"].strip()}})
            session["name"] = request.form["name"].strip(); flash("Profile updated.", "success")
        elif request.form.get("action") == "password":
            if not check_password_hash(u["password"], request.form["current"]): flash("Current password is wrong.", "error")
            elif len(request.form["new"]) < 6: flash("New password must be at least 6 characters.", "error")
            else:
                users.update_one({"_id": u["_id"]}, {"$set": {"password": generate_password_hash(request.form["new"])}}); flash("Password changed.", "success")
        elif request.form.get("action") == "delete":
            history.delete_many({"user_id": session["user_id"]}); users.delete_one({"_id": u["_id"]}); session.clear()
            flash("Account deleted.", "success"); return redirect(url_for("login"))
        return redirect(url_for("account"))
    return render_template("account.html", u=u)

if __name__ == "__main__":
    app.run(debug=config.DEBUG, port=config.PORT)
