# Placement Portal

## How to run

```
cd myproject
python -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt
python app.py
```

Go to http://127.0.0.1:5000

## Default admin login
Email: admin@placement.com
Password: admin@123

## Folder structure
myproject/
  app.py
  config.py
  models.py
  routes/
    auth.py
    admin.py
    student.py
    company.py
  templates/
    base/
    login/
    admin/
    student/
    company/
  static/
    css/
    uploads/
  database/
