from functools import wraps
from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, send_from_directory
from flask_login import login_required, current_user
from models import db, CompanyData, Job, Apply

comp = Blueprint('comp', __name__)


def comp_only(f):
    @wraps(f)
    @login_required
    def check(*a,**kw):
        if current_user.role != 'company':
            flash('Companies only', 'danger')
            return redirect(url_for('auth.home_page'))
        return f(*a,**kw)
    return check


@comp.route('/dashboard')
@comp_only
def dashboard():
    cd = current_user.c_data
    myjobs = Job.query.filter_by(cid=cd.id).order_by(Job.added.desc()).all()
    total = sum(len(j.apps) for j in myjobs)
    return render_template('company/dashboard.html', cd=cd, myjobs=myjobs, total=total)


@comp.route('/editprofile', methods=['GET','POST'])
@comp_only
def edit_profile():
    cd = current_user.c_data
    if request.method == 'POST':
        cd.cname = request.form.get('cname', cd.cname)
        cd.hrname = request.form.get('hrname', cd.hrname)
        cd.website = request.form.get('website', cd.website)
        cd.desc = request.form.get('desc', cd.desc)
        cd.city = request.form.get('city', cd.city)
        db.session.commit()
        flash('Saved', 'success')
        return redirect(url_for('comp.dashboard'))
    return render_template('company/editprofile.html', cd=cd)


@comp.route('/postjob', methods=['GET','POST'])
@comp_only
def post_job():
    cd = current_user.c_data
    if request.method == 'POST':
        t = request.form.get('title','').strip()
        if not t:
            flash('Title is required', 'danger')
            return redirect(url_for('comp.post_job'))
        d1 = request.form.get('jdate')
        d2 = request.form.get('deadline')
        j = Job(
            cid=cd.id, title=t,
            desc=request.form.get('desc'),
            salary=request.form.get('salary'),
            mingpa=float(request.form.get('mingpa',0) or 0),
            depts=request.form.get('depts'),
            jdate=datetime.strptime(d1,'%Y-%m-%d').date() if d1 else None,
            deadline=datetime.strptime(d2,'%Y-%m-%d').date() if d2 else None,
            status='pending'
        )
        db.session.add(j)
        db.session.commit()
        flash('Job posted. Waiting for admin approval', 'success')
        return redirect(url_for('comp.dashboard'))
    return render_template('company/postjob.html')


@comp.route('/editjob/<int:jid>', methods=['GET','POST'])
@comp_only
def edit_job(jid):
    j = Job.query.get_or_404(jid)
    cd = current_user.c_data
    if j.cid != cd.id:
        flash('Not allowed', 'danger')
        return redirect(url_for('comp.dashboard'))
    if request.method == 'POST':
        j.title = request.form.get('title', j.title)
        j.desc = request.form.get('desc', j.desc)
        j.salary = request.form.get('salary', j.salary)
        j.depts = request.form.get('depts', j.depts)
        try:
            j.mingpa = float(request.form.get('mingpa', j.mingpa))
        except:
            pass
        d1 = request.form.get('jdate')
        d2 = request.form.get('deadline')
        if d1: j.jdate = datetime.strptime(d1,'%Y-%m-%d').date()
        if d2: j.deadline = datetime.strptime(d2,'%Y-%m-%d').date()
        db.session.commit()
        flash('Saved', 'success')
        return redirect(url_for('comp.dashboard'))
    return render_template('company/editjob.html', j=j)


@comp.route('/closejob/<int:jid>')
@comp_only
def close_job(jid):
    j = Job.query.get_or_404(jid)
    if j.cid != current_user.c_data.id:
        flash('Not allowed', 'danger')
        return redirect(url_for('comp.dashboard'))
    j.status = 'closed'
    db.session.commit()
    flash('Job closed', 'info')
    return redirect(url_for('comp.dashboard'))


@comp.route('/deletejob/<int:jid>')
@comp_only
def delete_job(jid):
    j = Job.query.get_or_404(jid)
    if j.cid != current_user.c_data.id:
        flash('Not allowed', 'danger')
        return redirect(url_for('comp.dashboard'))
    db.session.delete(j)
    db.session.commit()
    flash('Deleted', 'warning')
    return redirect(url_for('comp.dashboard'))


@comp.route('/applicants/<int:jid>')
@comp_only
def applicants(jid):
    j = Job.query.get_or_404(jid)
    if j.cid != current_user.c_data.id:
        flash('Not allowed', 'danger')
        return redirect(url_for('comp.dashboard'))
    apps = Apply.query.filter_by(jid=jid).all()
    return render_template('company/applicants.html', j=j, apps=apps)


@comp.route('/updateapp/<int:aid>', methods=['POST'])
@comp_only
def update_app(aid):
    a = Apply.query.get_or_404(aid)
    if a.job.cid != current_user.c_data.id:
        flash('Not allowed', 'danger')
        return redirect(url_for('comp.dashboard'))
    s = request.form.get('result')
    if s in ('shortlisted','selected','rejected','applied'):
        a.result = s
        db.session.commit()
        flash('Updated', 'success')
    return redirect(url_for('comp.applicants', jid=a.jid))


@comp.route('/getcv/<fname>')
@comp_only
def get_cv(fname):
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], fname, as_attachment=True)
