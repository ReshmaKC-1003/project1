from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import random

app = Flask(__name__)
app.secret_key = "gymsecret123"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///gym.db'
db = SQLAlchemy(app)

# ---------- MODELS ----------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))

class Workout(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    workout_type = db.Column(db.String(100))
    duration = db.Column(db.Integer)  # minutes
    calories_burned = db.Column(db.Integer)
    date = db.Column(db.DateTime, default=datetime.utcnow)

# ---------- ROUTES ----------
@app.route('/')
def home():
    return render_template("index.html")

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        if not name or not email or not password:
            return "Please fill all fields", 400
        user = User(name=name, email=email, password=password)
        db.session.add(user)
        db.session.commit()
        return redirect('/login')
    return render_template("register.html")

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email, password=password).first()
        if user:
            session['user_id'] = user.id
            return redirect('/dashboard')
        return render_template("login.html", error="Invalid credentials")
    return render_template("login.html")

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

@app.route('/dashboard', methods=['GET','POST'])
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')
    
    user = User.query.get(session['user_id'])
    
    # Add workout
    if request.method == 'POST':
        workout_type = request.form.get('workout_type')
        duration = int(request.form.get('duration'))
        calories_burned = int(request.form.get('calories_burned'))
        workout = Workout(user_id=user.id, workout_type=workout_type,
                          duration=duration, calories_burned=calories_burned)
        db.session.add(workout)
        db.session.commit()
    
    workouts = Workout.query.filter_by(user_id=user.id).all()
    total_calories = sum([w.calories_burned for w in workouts])
    total_duration = sum([w.duration for w in workouts])
    
    # Daily tip
    tips = [
        "Drink plenty of water before and after workouts.",
        "Warm up properly to avoid injuries.",
        "Consistency is key for fitness progress.",
        "Include both cardio and strength training.",
        "Get at least 7-8 hours of sleep daily."
    ]
    tip = random.choice(tips)
    
    return render_template("dashboard.html", user=user, workouts=workouts,
                           total_calories=total_calories, total_duration=total_duration,
                           tip=tip)

# ---------- CREATE DB ----------
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
