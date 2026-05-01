from flask import Flask, render_template, redirect, request
from models import db, User, Project, Task
from flask_login import LoginManager, login_user, login_required, logout_user, current_user

app = Flask(__name__)
app.secret_key = "secret"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.sqlite3'
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def home():
    return redirect('/login')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        user = User(
            name=request.form['name'],
            email=request.form['email'],
            password=request.form['password'],
            role=request.form['role']
        )
        db.session.add(user)
        db.session.commit()
        return redirect('/login')
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(
            email=request.form['email'],
            password=request.form['password']
        ).first()
        if user:
            login_user(user)
            return redirect('/dashboard')
    return render_template('login.html')

@app.route('/dashboard')
@login_required
def dashboard():
    tasks = Task.query.all()
    return render_template('dashboard.html', tasks=tasks)

@app.route('/create_project', methods=['GET', 'POST'])
@login_required
def create_project():
    if current_user.role != 'admin':
        return "Access Denied"

    if request.method == 'POST':
        project = Project(
            name=request.form['name'],
            created_by=current_user.id
        )
        db.session.add(project)
        db.session.commit()
        return redirect('/dashboard')

    return render_template('create_project.html')

@app.route('/create_task', methods=['GET', 'POST'])
@login_required
def create_task():
    if request.method == 'POST':
        task = Task(
            title=request.form['title'],
            status="todo",
            assigned_to=request.form['assigned_to'],
            project_id=request.form['project_id']
        )
        db.session.add(task)
        db.session.commit()
        return redirect('/dashboard')

    users = User.query.all()
    projects = Project.query.all()
    return render_template('create_task.html', users=users, projects=projects)

@app.route('/update_task/<int:id>')
@login_required
def update_task(id):
    task = Task.query.get(id)

    if task.status == "todo":
        task.status = "in_progress"
    elif task.status == "in_progress":
        task.status = "done"

    db.session.commit()
    return redirect('/dashboard')

@app.route('/logout')
def logout():
    logout_user()
    return redirect('/login')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
    