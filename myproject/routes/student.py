import os
from functools import wraps
from datetime import date
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, send_from_directory
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import db, StudentData, Job, Apply

stu = Blueprint('stu', __name__)


def stu_only(f):
    @wraps(f)
    @login_required
    def check(*a,**kw):
        if current_user.role != 'student':
            flash('Students only', 'danger')
            return redirect(url_for('auth.home_page'))
        return f(*a,**kw)
    return check


@stu.route('/dashboard')
@stu_only
def dashboard():
    sd = current_user.s_data
    myapps = Apply.query.filter_by(sid=sd.id).all()
    today = date.today()
    openjobs = Job.query.filter(Job.status=='approved', Job.deadline>=today).order_by(Job.added.desc()).all()
    appset = {a.jid for a in myapps}
    return render_template('student/dashboard.html', sd=sd, myapps=myapps, openjobs=openjobs, appset=appset)


@stu.route('/editprofile', methods=['GET','POST'])
@stu_only
def edit_profile():
    sd = current_user.s_data
    if request.method == 'POST':
        sd.name = request.form.get('name', sd.name)
        sd.phone = request.form.get('phone', sd.phone)
        sd.dept = request.form.get('dept', sd.dept)
        sd.skills = request.form.get('skills', sd.skills)
        try:
            sd.gpa = float(request.form.get('gpa', sd.gpa))
        except:
            pass
        if 'resume' in request.files:
            rv = request.files['resume']
            if rv and rv.filename:
                ext = rv.filename.rsplit('.',1)[-1].lower()
                if ext in {'pdf','doc','docx'}:
                    fn = secure_filename(rv.filename)
                    rv.save(os.path.join(current_app.config['UPLOAD_FOLDER'], fn))
                    sd.resume = fn
                else:
                    flash('Only pdf doc docx allowed', 'danger')
                    return redirect(url_for('stu.edit_profile'))
        db.session.commit()
        flash('Profile saved', 'success')
        return redirect(url_for('stu.dashboard'))
    return render_template('student/editprofile.html', sd=sd)


@stu.route('/jobs')
@stu_only
def jobs():
    sd = current_user.s_data
    today = date.today()
    openjobs = Job.query.filter(Job.status=='approved', Job.deadline>=today).order_by(Job.added.desc()).all()
    appset = {a.jid for a in Apply.query.filter_by(sid=sd.id).all()}
    return render_template('student/jobs.html', openjobs=openjobs, appset=appset, sd=sd)


@stu.route('/apply/<int:jid>', methods=['POST'])
@stu_only
def apply_job(jid):
    sd = current_user.s_data
    j = Job.query.get_or_404(jid)
    if Apply.query.filter_by(sid=sd.id, jid=jid).first():
        flash('Already applied', 'warning')
        return redirect(url_for('stu.jobs'))
    deps = [d.strip() for d in (j.depts or '').split(',')]
    if sd.gpa < j.mingpa:
        flash('Your GPA is below minimum', 'danger')
        return redirect(url_for('stu.jobs'))
    if sd.dept not in deps and 'All' not in deps:
        flash('Your department is not eligible', 'danger')
        return redirect(url_for('stu.jobs'))
    a = Apply(sid=sd.id, jid=jid, result='applied')
    db.session.add(a)
    db.session.commit()
    flash('Applied successfully', 'success')
    return redirect(url_for('stu.myapps'))


@stu.route('/myapps')
@stu_only
def myapps():
    sd = current_user.s_data
    data = Apply.query.filter_by(sid=sd.id).order_by(Apply.when.desc()).all()
    return render_template('student/myapps.html', data=data)


@stu.route('/getcv')
@stu_only
def get_cv():
    sd = current_user.s_data
    if not sd.resume:
        flash('No CV uploaded', 'warning')
        return redirect(url_for('stu.dashboard'))
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], sd.resume, as_attachment=True)
