
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import date

app = Flask(__name__)

# App Configuration
app.config['SECRET_KEY'] = 'my_health_tracker_secret_123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///health.db'
app.config['SESSION_PERMANENT'] = True

db = SQLAlchemy(app)


# User Database Table
class User(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)


# Daily Water Intake Table
class WaterIntake(db.Model):

    __tablename__ = 'daily_water_intake'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    water_date = db.Column(db.String(10), nullable=False)
    glasses = db.Column(db.Integer, default=0)


# BMI Calculation Table
class BMICalculation(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    height = db.Column(db.Float, nullable=False)
    weight = db.Column(db.Float, nullable=False)
    bmi = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)


# Home Page
@app.route('/')
def home():
    return render_template('index.html')


# Registration Page
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash('Email already registered!')
            return redirect(url_for('register'))

        hashed_password = generate_password_hash(password)

        new_user = User(
            name=name,
            email=email,
            password=hashed_password
        )

        db.session.add(new_user)
        db.session.commit()

        flash('Registration successful! Please login.')
        return redirect(url_for('login'))

    return render_template('register.html')


# Login Page
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):

            session.clear()
            session['user_id'] = user.id
            session['user_name'] = user.name
            session.permanent = True

            flash('Login successful!')
            return redirect(url_for('dashboard'))

        else:
            flash('Invalid email or password!')
            return redirect(url_for('login'))

    return render_template('login.html')


# Dashboard Page
@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    user = db.session.get(User, session['user_id'])

    if user is None:
        session.clear()
        return redirect(url_for('login'))

    today = date.today().isoformat()

    # Get Today's Water Intake
    water_record = WaterIntake.query.filter_by(
        user_id=user.id,
        water_date=today
    ).first()

    if water_record:
        water_glasses = water_record.glasses
    else:
        water_glasses = 0

    # Get Latest BMI Record
    bmi_record = BMICalculation.query.filter_by(
        user_id=user.id
    ).order_by(BMICalculation.id.desc()).first()

    return render_template(
        'dashboard.html',
        user=user,
        water_glasses=water_glasses,
        bmi_record=bmi_record
    )


# Add Water
@app.route('/add_water', methods=['POST'])
def add_water():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    today = date.today().isoformat()
    user_id = session['user_id']

    water_record = WaterIntake.query.filter_by(
        user_id=user_id,
        water_date=today
    ).first()

    if water_record is None:

        water_record = WaterIntake(
            user_id=user_id,
            water_date=today,
            glasses=0
        )

        db.session.add(water_record)

    if water_record.glasses < 8:
        water_record.glasses += 1
        db.session.commit()

    return redirect(url_for('dashboard'))


# Calculate BMI
@app.route('/calculate_bmi', methods=['POST'])
def calculate_bmi():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    try:
        height = float(request.form['height'])
        weight = float(request.form['weight'])

        if height <= 0 or weight <= 0:
            flash('Height and weight must be greater than zero!')
            return redirect(url_for('dashboard'))

        if height > 300 or weight > 500:
            flash('Please enter valid height and weight!')
            return redirect(url_for('dashboard'))

        height_in_meters = height / 100

        bmi = weight / (height_in_meters ** 2)
        bmi = round(bmi, 2)

        if bmi < 18.5:
            category = 'Underweight'
        elif bmi < 25:
            category = 'Normal'
        elif bmi < 30:
            category = 'Overweight'
        else:
            category = 'Obese'

        new_bmi = BMICalculation(
            user_id=session['user_id'],
            height=height,
            weight=weight,
            bmi=bmi,
            category=category
        )

        db.session.add(new_bmi)
        db.session.commit()

        flash('BMI calculated successfully!')

    except ValueError:
        flash('Please enter valid numbers!')

    return redirect(url_for('dashboard'))


# Logout
@app.route('/logout')
def logout():

    session.clear()
    flash('You have logged out successfully!')

    return redirect(url_for('login'))


# Create Database Tables
if __name__ == '__main__':

    with app.app_context():
        db.create_all()

    app.run(debug=True)
