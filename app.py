from flask import Flask, render_template, redirect, url_for, request, session, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import date
from sqlalchemy.exc import IntegrityError
from calendar import monthrange
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "secretkey"

# ---------------- DATABASE ----------------
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ---------------- MODELS ----------------

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    course = db.Column(db.String(100), nullable=False)
    branch = db.Column(db.String(100), nullable=False)
    roll_no = db.Column(db.Integer, nullable=False)
    address = db.Column(db.String(200), nullable=False)


class Teacher(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

    email = db.Column(db.String(120), unique=True)
    phone = db.Column(db.String(20), unique=True)

    password = db.Column(db.String(200), nullable=False)

class Marks(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    student_id = db.Column(
        db.Integer,
        db.ForeignKey('student.id'),
        nullable=False
    )

    subject = db.Column(
        db.String(100),
        nullable=False
    )

    sessional1 = db.Column(db.Integer, nullable=False)
    sessional2 = db.Column(db.Integer, nullable=False)
    put = db.Column(db.Integer, nullable=False)

    total_internal = db.Column(db.Integer, nullable=False)

    total = db.Column(db.Integer, nullable=False)
    
class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(10), nullable=False)


# ---------------- HOME ----------------
@app.route("/")
def home():
    if "user" in session:
        return redirect(url_for("dashboard"))

    if "teacher" in session:
        return redirect(url_for("teacher_dashboard"))

    return redirect(url_for("login"))


# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        identifier = request.form["identifier"]
        password = request.form["password"]

        email = None
        phone = None

        if "@" in identifier:
            email = identifier
        else:
            phone = identifier

        new_user = User(
            name=name,
            email=email,
            phone=phone,
            password=password
        )

        db.session.add(new_user)
        db.session.commit()

        flash("Account Created Successfully")
        return redirect(url_for("login"))

    return render_template("register.html")


# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        identifier = request.form.get("login")
        password = request.form.get("password")

        user = User.query.filter(
            (User.email == identifier) | (User.phone == identifier)
        ).first()

        if user and user.password == password:
            session["user"] = user.id
            return redirect(url_for("dashboard"))

        flash("Invalid Login")

    return render_template("login.html")


# ---------------- ADMIN DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect(url_for("login"))

    total_students = Student.query.count()
    total_teachers = Teacher.query.count()

    return render_template(
        "dashboard.html",
        total_students=total_students,
        total_teachers=total_teachers
    )


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------------- ADD STUDENT ----------------
@app.route("/add-student", methods=["GET", "POST"])
def add_student():

    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        student = Student(
            name=request.form["name"],
            email=request.form["email"],
            age=int(request.form["age"]),
            course=request.form["course"],
            branch=request.form["branch"],
            roll_no=int(request.form["roll_no"]),
            address=request.form["address"]
        )

        db.session.add(student)
        db.session.commit()

        flash("Student Added Successfully")
        return redirect(url_for("students"))

    return render_template("add_student.html")


# ---------------- STUDENTS LIST ----------------
@app.route("/students")
def students():

    if "user" not in session:
        return redirect(url_for("login"))

    students = Student.query.all()

    return render_template(
        "students.html",
        students=students
    )


# ---------------- ADD TEACHER ----------------
@app.route("/add-teacher", methods=["GET", "POST"])
def add_teacher():

    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        teacher = Teacher(
            name=request.form["name"],
            email=request.form["email"],
            password=generate_password_hash(request.form["password"])
        )

        db.session.add(teacher)

        try:
            db.session.commit()
            flash("Teacher Added Successfully")

        except IntegrityError:
            db.session.rollback()
            flash("Email already exists")

        return redirect(url_for("teachers"))

    return render_template("add_teacher.html")


# ---------------- TEACHER LIST ----------------
@app.route("/teachers")
def teachers():

    if "user" not in session:
        return redirect(url_for("login"))

    teachers = Teacher.query.all()

    return render_template(
        "teacher.html",
        teachers=teachers
    )


# ---------------- TEACHER LOGIN ----------------
@app.route("/teacher-login", methods=["GET", "POST"])
def teacher_login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        teacher = Teacher.query.filter_by(email=email).first()

        if teacher and check_password_hash(teacher.password, password):

            session["teacher"] = teacher.id
            return redirect(url_for("teacher_dashboard"))

        flash("Invalid Login")

    return render_template("teacher_login.html")


# ---------------- TEACHER DASHBOARD ----------------
@app.route("/teacher-dashboard")
def teacher_dashboard():

    if "teacher" not in session:
        return redirect(url_for("teacher_login"))

    students = Student.query.all()

    return render_template(
        "teacher_dashboard.html",
        students=students,
        total_students=len(students)
    )


# ---------------- TEACHER STUDENT LIST ----------------
@app.route("/teacher/students")
def teacher_students():

    if "teacher" not in session:
        return redirect(url_for("teacher_login"))

    students = Student.query.all()

    return render_template(
        "students.html",
        students=students
    )
    
    
# ---------------- detail ----------------
@app.route("/student/<int:student_id>")
def student_detail(student_id):

    if "teacher" not in session:
        return redirect(url_for("teacher_login"))

    student = Student.query.get_or_404(student_id)

    marks = Marks.query.filter_by(student_id=student.id).all()

    attendance = Attendance.query.filter_by(
        student_id=student.id
    ).order_by(Attendance.date.desc()).all()

    return render_template(
        "student_detail.html",
        student=student,
        marks=marks,
        attendance=attendance
    )

# ---------------- ADD MARKS ----------------
@app.route("/add-marks/<int:student_id>", methods=["GET", "POST"])
def add_marks(student_id):

    if "teacher" not in session:
        return redirect(url_for("teacher_login"))

    student = Student.query.get_or_404(student_id)

    if request.method == "POST":

        subject = request.form["subject"]
        sessional1 = int(request.form.get("sessional1") or 0)
        sessional2 = int(request.form.get("sessional2") or 0)
        put = int(request.form.get("put") or 0)
        internal = int(request.form.get("total_internal") or 0)
        # total auto calculate
        total = sessional1 + sessional2 + put + internal

        # duplicate subject check
        existing = Marks.query.filter_by(
            student_id=student.id,
            subject=subject
        ).first()

        if existing:
            flash("Subject already added for this student!")
            return redirect(url_for("add_marks", student_id=student.id))

        marks = Marks(
            student_id=student.id,
            subject=subject,
            sessional1=sessional1,
            sessional2=sessional2,
            put=put,
            total_internal=internal,
            total=total
        )

        db.session.add(marks)
        db.session.commit()

        flash("Marks Added Successfully")
        return redirect(url_for("teacher_dashboard"))

    return render_template(
        "add_marks.html",
        student=student
    )


@app.route("/edit-marks/<int:mark_id>", methods=["GET","POST"])
def edit_marks(mark_id):

    if "teacher" not in session:
        return redirect(url_for("teacher_login"))

    mark = Marks.query.get_or_404(mark_id)

    if request.method == "POST":

        # DELETE button press
        if "delete" in request.form:
            student_id = mark.student_id
            db.session.delete(mark)
            db.session.commit()
            flash("Marks Deleted")
            return redirect(url_for("student_detail", student_id=student_id))

        # UPDATE marks
        mark.sessional1 = int(request.form["sessional1"])
        mark.sessional2 = int(request.form["sessional2"])
        mark.put = int(request.form["put"])
        mark.total_internal = int(request.form["total_internal"])

        mark.total = (
            mark.sessional1 +
            mark.sessional2 +
            mark.put +
            mark.total_internal
        )

        db.session.commit()

        flash("Marks Updated")

        return redirect(url_for("student_detail", student_id=mark.student_id))

    return render_template("edit_marks.html", mark=mark)


# ---------------- ADD ATTENDANCE ----------------
@app.route("/add-attendance/<int:student_id>", methods=["GET", "POST"])
def add_attendance(student_id):

    if "teacher" not in session:
        return redirect(url_for("teacher_login"))

    student = Student.query.get_or_404(student_id)

    today = date.today()
    year = today.year
    month = today.month

    days_in_month = monthrange(year, month)[1]

    month_days = [
        date(year, month, day)
        for day in range(1, days_in_month + 1)
    ]

    if request.method == "POST":

        for day in month_days:

            status = request.form.get(f"status_{day.day}")

            if status:

                attendance = Attendance.query.filter_by(
                    student_id=student.id,
                    date=day
                ).first()

                if attendance:
                    attendance.status = status

                else:
                    new_attendance = Attendance(
                        student_id=student.id,
                        date=day,
                        status=status
                    )

                    db.session.add(new_attendance)

        db.session.commit()

        flash("Attendance Updated")

        return redirect(url_for("teacher_dashboard"))

    existing_attendance = {
        att.date.day: att.status
        for att in Attendance.query.filter_by(student_id=student.id).all()
    }

    return render_template(
        "add_attendance.html",
        student=student,
        month_days=month_days,
        existing_attendance=existing_attendance
    )


# ---------------- RUN ----------------
if __name__ == "__main__":

    with app.app_context():
        #db.drop_all()
        db.create_all()

    app.run(debug=True)