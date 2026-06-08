from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(200), unique=True, nullable=False)
    pwd = db.Column(db.String(300), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), default='pending')
    joined = db.Column(db.DateTime, default=datetime.utcnow)

    s_data = db.relationship('StudentData', backref='user', uselist=False, cascade='all, delete-orphan')
    c_data = db.relationship('CompanyData', backref='user', uselist=False, cascade='all, delete-orphan')
    pw_req = db.relationship('PwReset', backref='user', cascade='all, delete-orphan')

    def set_pwd(self, p):
        self.pwd = generate_password_hash(p)

    def check_pwd(self, p):
        return check_password_hash(self.pwd, p)


class StudentData(db.Model):
    __tablename__ = 'student'
    id = db.Column(db.Integer, primary_key=True)
    uid = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(15))
    dept = db.Column(db.String(100))
    gpa = db.Column(db.Float, default=0.0)
    skills = db.Column(db.Text)
    resume = db.Column(db.String(300))

    myapps = db.relationship('Apply', backref='student', cascade='all, delete-orphan')


class CompanyData(db.Model):
    __tablename__ = 'company'
    id = db.Column(db.Integer, primary_key=True)
    uid = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    cname = db.Column(db.String(150), nullable=False)
    hrname = db.Column(db.String(100))
    website = db.Column(db.String(200))
    desc = db.Column(db.Text)
    city = db.Column(db.String(100))

    jobs = db.relationship('Job', backref='company', cascade='all, delete-orphan')


class Job(db.Model):
    __tablename__ = 'job'
    id = db.Column(db.Integer, primary_key=True)
    cid = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    desc = db.Column(db.Text)
    salary = db.Column(db.String(50))
    mingpa = db.Column(db.Float, default=0.0)
    depts = db.Column(db.Text)
    jdate = db.Column(db.Date)
    deadline = db.Column(db.Date)
    status = db.Column(db.String(20), default='pending')
    added = db.Column(db.DateTime, default=datetime.utcnow)

    apps = db.relationship('Apply', backref='job', cascade='all, delete-orphan')


class Apply(db.Model):
    __tablename__ = 'apply'
    id = db.Column(db.Integer, primary_key=True)
    sid = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    jid = db.Column(db.Integer, db.ForeignKey('job.id'), nullable=False)
    result = db.Column(db.String(20), default='applied')
    when = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.UniqueConstraint('sid', 'jid'),)


class PwReset(db.Model):
    __tablename__ = 'pwreset'
    id = db.Column(db.Integer, primary_key=True)
    uid = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    msg = db.Column(db.Text)
    done = db.Column(db.Boolean, default=False)
    reqtime = db.Column(db.DateTime, default=datetime.utcnow)
