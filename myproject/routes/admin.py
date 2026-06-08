from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, flash, request, send_from_directory, current_app
from flask_login import login_required, current_user
from models import db, User, StudentData, CompanyData, Job, Apply, PwReset

adm = Blueprint('adm', __name__)


def only_admin(f):
    @wraps(f)
    @login_required
    def check(*a, **kw):
        if current_user.role != 'admin':
            flash('Only admin can access this', 'danger')
            return redirect(url_for('auth.home_page'))
        return f(*a, **kw)
    return check


@adm.route('/dashboard')
@only_admin
def dashboard():
    ts = StudentData.query.count()
    tc = CompanyData.query.count()
    tj = Job.query.count()
    ta = Apply.query.count()
    sel = Apply.query.filter_by(result='selected').count()
    shl = Apply.query.filter_by(result='shortlisted').count()
    pw = PwReset.query.filter_by(done=False).count()
    ps = User.query.filter_by(role='student', status='pending').count()
    pc = User.query.filter_by(role='company', status='pending').count()
    pj = Job.query.filter_by(status='pending').count()
    return render_template('admin/dashboard.html',
        ts=ts, tc=tc, tj=tj, ta=ta,
        sel=sel, shl=shl, pw=pw,
        ps=ps, pc=pc, pj=pj)


@adm.route('/students')
@only_admin
def students():
    q = request.args.get('q','').strip()
    x = User.query.filter_by(role='student')
    if q:
        x = x.join(StudentData).filter(
            db.or_(
                StudentData.name.ilike(f'%{q}%'),
                User.email.ilike(f'%{q}%'),
                StudentData.phone.ilike(f'%{q}%'),
                User.id == (int(q) if q.isdigit() else -1)
            )
        )
    data = x.all()
    return render_template('admin/students.html', data=data, q=q)


@adm.route('/students/<int:uid>/<act>')
@only_admin
def student_action(uid, act):
    u = User.query.get_or_404(uid)
    mp = {'approve':'approved','reject':'rejected','block':'blocked'}
    if act in mp:
        u.status = mp[act]
        db.session.commit()
        flash('Done', 'success')
    elif act == 'delete':
        db.session.delete(u)
        db.session.commit()
        flash('Deleted', 'warning')
    return redirect(url_for('adm.students'))


@adm.route('/students/edit/<int:uid>', methods=['GET','POST'])
@only_admin
def edit_student(uid):
    u = User.query.get_or_404(uid)
    sd = u.s_data
    if request.method == 'POST':
        sd.name = request.form.get('name', sd.name)
        sd.phone = request.form.get('phone', sd.phone)
        sd.dept = request.form.get('dept', sd.dept)
        sd.skills = request.form.get('skills', sd.skills)
        try:
            sd.gpa = float(request.form.get('gpa', sd.gpa))
        except:
            pass
        db.session.commit()
        flash('Saved', 'success')
        return redirect(url_for('adm.students'))
    return render_template('admin/editstudent.html', u=u, sd=sd)


@adm.route('/students/cv/<int:uid>')
@only_admin
def see_cv(uid):
    u = User.query.get_or_404(uid)
    sd = u.s_data
    if not sd or not sd.resume:
        flash('No resume found', 'warning')
        return redirect(url_for('adm.students'))
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], sd.resume, as_attachment=False)


@adm.route('/companies')
@only_admin
def companies():
    q = request.args.get('q','').strip()
    x = User.query.filter_by(role='company')
    if q:
        x = x.join(CompanyData).filter(CompanyData.cname.ilike(f'%{q}%'))
    data = x.all()
    return render_template('admin/companies.html', data=data, q=q)


@adm.route('/companies/<int:uid>/<act>')
@only_admin
def company_action(uid, act):
    u = User.query.get_or_404(uid)
    mp = {'approve':'approved','reject':'rejected','block':'blocked'}
    if act in mp:
        u.status = mp[act]
        db.session.commit()
        flash('Done', 'success')
    elif act == 'delete':
        db.session.delete(u)
        db.session.commit()
        flash('Deleted', 'warning')
    return redirect(url_for('adm.companies'))


@adm.route('/companies/edit/<int:uid>', methods=['GET','POST'])
@only_admin
def edit_company(uid):
    u = User.query.get_or_404(uid)
    cd = u.c_data
    if request.method == 'POST':
        cd.cname = request.form.get('cname', cd.cname)
        cd.hrname = request.form.get('hrname', cd.hrname)
        cd.website = request.form.get('website', cd.website)
        cd.desc = request.form.get('desc', cd.desc)
        cd.city = request.form.get('city', cd.city)
        db.session.commit()
        flash('Saved', 'success')
        return redirect(url_for('adm.companies'))
    return render_template('admin/editcompany.html', u=u, cd=cd)


@adm.route('/jobs')
@only_admin
def jobs():
    alljobs = Job.query.order_by(Job.added.desc()).all()
    return render_template('admin/jobs.html', alljobs=alljobs)


@adm.route('/jobs/<int:jid>/<act>')
@only_admin
def job_action(jid, act):
    j = Job.query.get_or_404(jid)
    if act == 'approve':
        j.status = 'approved'
        flash('Approved', 'success')
    elif act == 'reject':
        j.status = 'rejected'
        flash('Rejected', 'warning')
    elif act == 'disable':
        j.status = 'disabled'
        flash('Disabled', 'warning')
    elif act == 'delete':
        db.session.delete(j)
        flash('Deleted', 'danger')
    db.session.commit()
    return redirect(url_for('adm.jobs'))


@adm.route('/jobs/edit/<int:jid>', methods=['GET','POST'])
@only_admin
def edit_job(jid):
    j = Job.query.get_or_404(jid)
    if request.method == 'POST':
        j.title = request.form.get('title', j.title)
        j.desc = request.form.get('desc', j.desc)
        j.salary = request.form.get('salary', j.salary)
        j.depts = request.form.get('depts', j.depts)
        try:
            j.mingpa = float(request.form.get('mingpa', j.mingpa))
        except:
            pass
        from datetime import datetime
        d1 = request.form.get('jdate')
        d2 = request.form.get('deadline')
        if d1:
            j.jdate = datetime.strptime(d1,'%Y-%m-%d').date()
        if d2:
            j.deadline = datetime.strptime(d2,'%Y-%m-%d').date()
        db.session.commit()
        flash('Saved', 'success')
        return redirect(url_for('adm.jobs'))
    return render_template('admin/editjob.html', j=j)


@adm.route('/allapps')
@only_admin
def all_apps():
    cid = request.args.get('cid', type=int)
    jid = request.args.get('jid', type=int)

    if jid and not cid:
        jobj = Job.query.get(jid)
        if jobj:
            cid = jobj.cid

    q = Apply.query
    if jid:
        q = q.filter_by(jid=jid)
    elif cid:
        q = q.join(Job).filter(Job.cid == cid)

    apps = q.order_by(Apply.when.desc()).all()
    allcomps = CompanyData.query.all()
    filtjobs = Job.query.filter_by(cid=cid).all() if cid else Job.query.all()

    return render_template('admin/allapps.html',
        apps=apps, allcomps=allcomps, filtjobs=filtjobs,
        selc=cid, selj=jid)


@adm.route('/pwreqs')
@only_admin
def pw_reqs():
    pending = PwReset.query.filter_by(done=False).order_by(PwReset.reqtime.desc()).all()
    resolved = PwReset.query.filter_by(done=True).order_by(PwReset.reqtime.desc()).limit(10).all()
    return render_template('admin/pwreqs.html', pending=pending, resolved=resolved)


@adm.route('/pwreqs/<int:rid>', methods=['GET','POST'])
@only_admin
def fix_pw(rid):
    r = PwReset.query.get_or_404(rid)
    if r.done:
        flash('Already resolved', 'info')
        return redirect(url_for('adm.pw_reqs'))
    if request.method == 'POST':
        np = request.form.get('newpw','').strip()
        cp = request.form.get('confirmpw','').strip()
        if len(np) < 6:
            flash('Password must be at least 6 characters', 'danger')
            return redirect(url_for('adm.fix_pw', rid=rid))
        if np != cp:
            flash('Passwords do not match', 'danger')
            return redirect(url_for('adm.fix_pw', rid=rid))
        r.user.set_pwd(np)
        r.done = True
        db.session.commit()
        flash('Password updated', 'success')
        return redirect(url_for('adm.pw_reqs'))
    return render_template('admin/fixpw.html', r=r)


@adm.route('/newadmin', methods=['GET','POST'])
@only_admin
def new_admin():
    if request.method == 'POST':
        e = request.form.get('email','').strip()
        p = request.form.get('password','').strip()
        if not e or not p or len(p) < 6:
            flash('Email and password needed (min 6 chars)', 'danger')
            return redirect(url_for('adm.new_admin'))
        if User.query.filter_by(email=e).first():
            flash('Email taken', 'danger')
            return redirect(url_for('adm.new_admin'))
        u = User(email=e, role='admin', status='approved')
        u.set_pwd(p)
        db.session.add(u)
        db.session.commit()
        flash('New admin created', 'success')
        return redirect(url_for('adm.dashboard'))
    return render_template('admin/newadmin.html')


@adm.route('/changepw', methods=['GET','POST'])
@only_admin
def change_pw():
    if request.method == 'POST':
        op = request.form.get('oldpw','')
        np = request.form.get('newpw','').strip()
        cp = request.form.get('confirmpw','').strip()
        if not current_user.check_pwd(op):
            flash('Old password is wrong', 'danger')
            return redirect(url_for('adm.change_pw'))
        if len(np) < 6:
            flash('Min 6 characters needed', 'danger')
            return redirect(url_for('adm.change_pw'))
        if np != cp:
            flash('Passwords do not match', 'danger')
            return redirect(url_for('adm.change_pw'))
        current_user.set_pwd(np)
        db.session.commit()
        flash('Password changed', 'success')
        return redirect(url_for('adm.dashboard'))
    return render_template('admin/changepw.html')
