from flask import Flask, render_template, request, redirect, url_for, flash
from models import db, Student
from flask_migrate import Migrate

app = Flask(__name__)


app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///'  'students.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    students = Student.query.order_by(Student.name).all()
    return render_template('index.html', students=students)

@app.route('/add', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        name = request.form['name'].strip()
        age = request.form['age']
        course = request.form['course'].strip()

        if not name or not course or not age.isdigit():
            flash('Заполните все поля корректно!')
            return redirect(url_for('add_student'))

        existing = Student.query.filter_by(name=name).first()
        if existing:
            flash('Студент с таким именем уже существует!')
            return redirect(url_for('add_student'))

        student = Student(name=name, age=int(age), course=course)
        db.session.add(student)
        db.session.commit()
        return redirect(url_for('index'))

    return render_template('add_student.html')

@app.route('/delete/<int:id>')
def delete_student(id):
    student = Student.query.get(id)
    db.session.delete(student)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/update/<int:id>', methods=['GET', 'POST'])
def update_student(id):
    student = Student.query.get(id)

    if request.method == 'POST':
        name = request.form['name'].strip()
        course = request.form['course'].strip()

        if not name or not course:
            flash('Имя и курс не должны быть пустыми!')
            return redirect(url_for('update_student', id=id))


        existing = Student.query.filter(Student.name == name, Student.id != id).first()
        if existing:
            flash('Другой студент с таким именем уже существует!')
            return redirect(url_for('update_student', id=id))

        student.name = name
        student.course = course
        db.session.commit()
        return redirect(url_for('index'))

    return render_template('update.html', student=student)

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5001, debug=True)
