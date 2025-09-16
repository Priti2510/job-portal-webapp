from flask import Flask, render_template, request, redirect, session
from models import db, User, Job, Application
import config
import os

app = Flask(__name__)
app.config.from_object(config)

db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    jobs = Job.query.all()
    return render_template('index.html', jobs=jobs)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']
        
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            return "Username already exists. Please choose a different one."
        
        new_user = User(username=username, password=password, role=role)
        db.session.add(new_user)
        db.session.commit()
        return redirect('/login')
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session['user'] = user.username
            session['role'] = user.role
            return redirect('/dashboard')
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user' in session:
        role = session['role']
        if role == 'employer':
            jobs = Job.query.filter_by(employer_id=User.query.filter_by(username=session['user']).first().id).all()
            return render_template('dashboard.html', jobs=jobs, role=role)
        elif role == 'jobseeker':
            jobs = Job.query.all()
            return render_template('dashboard.html', jobs=jobs, role=role)
        elif role == 'admin':
            users = User.query.all()
            jobs = Job.query.all()
            return render_template('admin_dashboard.html', users=users, jobs=jobs)
    return redirect('/login')

@app.route('/post_job', methods=['POST'])
def post_job():
    if 'user' in session and session['role'] == 'employer':
        title = request.form['title']
        description = request.form['description']
        salary = request.form['salary']
        location = request.form['location']
        category = request.form['category']
        employer_id = User.query.filter_by(username=session['user']).first().id
        job = Job(title=title, description=description, salary=salary, location=location, category=category, employer_id=employer_id)
        db.session.add(job)
        db.session.commit()
    return redirect('/dashboard')

@app.route('/apply/<int:job_id>')
def apply(job_id):
    if 'user' in session and session['role'] == 'jobseeker':
        user_id = User.query.filter_by(username=session['user']).first().id
        application = Application(job_id=job_id, user_id=user_id)
        db.session.add(application)
        db.session.commit()
    return redirect('/dashboard')

@app.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('role', None)
    return redirect('/')

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
