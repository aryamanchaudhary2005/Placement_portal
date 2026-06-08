import os
from flask import Flask, redirect, url_for
from flask_login import LoginManager
import config
from models import db, User, PwReset


app = Flask(__name__)
app.config['SECRET_KEY'] = config.SECRET_KEY
app.config['SQLALCHEMY_DATABASE_URI'] = config.DB_URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = config.UPLOAD_PATH
app.config['MAX_CONTENT_LENGTH'] = config.MAX_SIZE

os.makedirs(config.UPLOAD_PATH, exist_ok=True)
os.makedirs(os.path.join(os.path.dirname(__file__), 'database'), exist_ok=True)

db.init_app(app)

lm = LoginManager(app)
lm.login_view = 'auth.home_page'
lm.login_message_category = 'warning'


@lm.user_loader
def get_user(uid):
    return User.query.get(int(uid))


@app.context_processor
def stuff():
    def pw_count():
        try:
            return PwReset.query.filter_by(done=False).count()
        except:
            return 0
    return dict(pw_count=pw_count)


from routes.auth import auth
from routes.admin import adm
from routes.student import stu
from routes.company import comp

app.register_blueprint(auth)
app.register_blueprint(adm, url_prefix='/admin')
app.register_blueprint(stu, url_prefix='/student')
app.register_blueprint(comp, url_prefix='/company')


@app.route('/')
def index():
    return redirect(url_for('auth.home_page'))


with app.app_context():
    db.create_all()
    if not User.query.filter_by(role='admin').first():
        u = User(email='admin@placement.com', role='admin', status='approved')
        u.set_pwd('admin@123')
        db.session.add(u)
        db.session.commit()


if __name__ == '__main__':
    app.run(debug=True)
