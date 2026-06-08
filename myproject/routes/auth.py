import os
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from models import db, User, StudentData, CompanyData, PwReset

auth = Blueprint('auth', __name__)


def check_file(fname):
    ok = {'pdf','doc','docx'}
    return '.' in fname and fname.rsplit('.',1)[1].lower() in ok


@auth.route('/home')
def home_page():
    return render_template('login/home.html')


@auth.route('/adminlogin', methods=['GET','POST'])
def admin_login():
    if request.method == 'POST':
        e = request.form.get('email','').strip()
        p = request.form.get('password','')
        u = User.query.filter_by(email=e, role='admin').first()
        if u and u.check_pwd(p) and u.status == 'approved':
            login_user(u)
            return redirect(url_for('adm.dashboard'))
        flash('Wrong email or password', 'danger')
    return render_template('login/adminlogin.html')


@auth.route('/studentlogin', methods=['GET','POST'])
def student_login():
    if request.method == 'POST':
        e = request.form.get('email','').strip()
        p = request.form.get('password','')
        u = User.query.filter_by(email=e, role='student').first()
        if u and u.check_pwd(p):
            if u.status == 'approved':
                login_user(u)
                return redirect(url_for('stu.dashboard'))
            elif u.status == 'pending':
                flash('Admin has not approved your account yet', 'warning')
            else:
                flash('Your account was rejected', 'danger')
        else:
            flash('Wrong email or password', 'danger')
    return render_template('login/studentlogin.html')


@auth.route('/studentregister', methods=['GET','POST'])
def student_register():
    if request.method == 'POST':
        e = request.form.get('email','').strip()
        p = request.form.get('password','')
        n = request.form.get('name','').strip()
        ph = request.form.get('phone','').strip()
        dp = request.form.get('dept','').strip()
        g = request.form.get('gpa',0)
        sk = request.form.get('skills','').strip()

        if not e or not p or not n:
            flash('Name email and password are required', 'danger')
            return redirect(url_for('auth.student_register'))

        if User.query.filter_by(email=e).first():
            flash('Email already exists', 'danger')
            return redirect(url_for('auth.student_register'))

        f = None
        if 'resume' in request.files:
            rv = request.files['resume']
            if rv and rv.filename and check_file(rv.filename):
                fn = secure_filename(rv.filename)
                rv.save(os.path.join(current_app.config['UPLOAD_FOLDER'], fn))
                f = fn

        u = User(email=e, role='student', status='pending')
        u.set_pwd(p)
        db.session.add(u)
        db.session.flush()

        sd = StudentData(uid=u.id, name=n, phone=ph, dept=dp,
                         gpa=float(g) if g else 0.0, skills=sk, resume=f)
        db.session.add(sd)
        db.session.commit()
        flash('Registered successfully. Wait for admin approval', 'success')
        return redirect(url_for('auth.student_login'))

    return render_template('login/studentregister.html')


@auth.route('/complogin', methods=['GET','POST'])
def comp_login():
    if request.method == 'POST':
        e = request.form.get('email','').strip()
        p = request.form.get('password','')
        u = User.query.filter_by(email=e, role='company').first()
        if u and u.check_pwd(p):
            if u.status == 'approved':
                login_user(u)
                return redirect(url_for('comp.dashboard'))
            elif u.status == 'pending':
                flash('Admin has not approved your company yet', 'warning')
            else:
                flash('Account rejected', 'danger')
        else:
            flash('Wrong email or password', 'danger')
    return render_template('login/complogin.html')


@auth.route('/compregister', methods=['GET','POST'])
def comp_register():
    if request.method == 'POST':
        e = request.form.get('email','').strip()
        p = request.form.get('password','')
        cn = request.form.get('cname','').strip()
        hr = request.form.get('hrname','').strip()
        web = request.form.get('website','').strip()
        dc = request.form.get('desc','').strip()
        ct = request.form.get('city','').strip()

        if not e or not p or not cn:
            flash('Company name email and password needed', 'danger')
            return redirect(url_for('auth.comp_register'))

        if User.query.filter_by(email=e).first():
            flash('Email already taken', 'danger')
            return redirect(url_for('auth.comp_register'))

        u = User(email=e, role='company', status='pending')
        u.set_pwd(p)
        db.session.add(u)
        db.session.flush()

        cd = CompanyData(uid=u.id, cname=cn, hrname=hr,
                         website=web, desc=dc, city=ct)
        db.session.add(cd)
        db.session.commit()
        flash('Company registered. Waiting for admin approval', 'success')
        return redirect(url_for('auth.comp_login'))

    return render_template('login/compregister.html')


@auth.route('/forgotpw', methods=['GET','POST'])
def forgot_pw():
    if request.method == 'POST':
        e = request.form.get('email','').strip()
        m = request.form.get('msg','').strip()
        u = User.query.filter_by(email=e).filter(User.role != 'admin').first()
        if not u:
            flash('No account found with this email', 'danger')
            return redirect(url_for('auth.forgot_pw'))
        already = PwReset.query.filter_by(uid=u.id, done=False).first()
        if already:
            flash('You already sent a request. Please wait for admin', 'warning')
            return redirect(url_for('auth.home_page'))
        req = PwReset(uid=u.id, msg=m)
        db.session.add(req)
        db.session.commit()
        flash('Request sent to admin. They will update your password soon', 'success')
        return redirect(url_for('auth.home_page'))
    return render_template('login/forgotpw.html')


@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out', 'info')
    return redirect(url_for('auth.home_page'))
