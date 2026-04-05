from app import db  # app.py me already db = SQLAlchemy(app) defined hai
from datetime import date

# ----------------- STUDENT -----------------
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)

    course = db.Column(db.String(100), nullable=False)
    branch = db.Column(db.String(100), nullable=False)

    roll_no = db.Column(db.Integer, unique=True, nullable=False, index=True)
    email = db.Column(db.String(100), unique=True, nullable=False, index=True)

    address = db.Column(db.Text, nullable=False)

    # ✅ Relationships
    marks = db.relationship("Marks", backref="student", cascade="all, delete-orphan")
    attendance = db.relationship("Attendance", backref="student", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Student {self.name}>"

# ----------------- TEACHER -----------------
class Teacher(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

    def __repr__(self):
        return f"<Teacher {self.name}>"
    
    # ----------------- USER (ADMIN LOGIN SYSTEM) -----------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    email = db.Column(db.String(100), unique=True, nullable=False)

    phone = db.Column(db.String(15), unique=True, nullable=False)

    password = db.Column(db.String(200), nullable=False)

    role = db.Column(db.String(20), default="admin")  # future use

    created_at = db.Column(db.Date, default=date.today)

    def __repr__(self):
        return f"<User {self.name}>"

# ----------------- MARKS -----------------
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

    __table_args__ = (
        db.UniqueConstraint(
            'student_id',
            'subject',
            name='unique_student_subject'
        ),
    )

    def __repr__(self):
        return f"<Marks Student:{self.student_id} Subject:{self.subject} Total:{self.total}>"
# ----------------- ATTENDANCE -----------------
class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    date = db.Column(db.Date, default=date.today, nullable=False)
    status = db.Column(db.String(10), nullable=False)  # Present / Absent

    __table_args__ = (
    db.UniqueConstraint('student_id', 'date', name='unique_student_date'),
    )
    def __repr__(self):
        return f"<Attendance Student:{self.student_id} Date:{self.date}>"