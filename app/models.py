from app import db
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True)
    email = db.Column(db.String(120), index=True, unique=True)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.Integer, default=0)  # 0: 普通用户, 1: 管理员
    
    def __repr__(self):
        return '<User {}>'.format(self.username)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        return self.role == 1

class SystemSetting(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    app_name = db.Column(db.String(128), default='政企智能舆情分析报告生成智能体应用系统')
    logo_url = db.Column(db.String(256), default='')
    
    def __repr__(self):
        return '<SystemSetting {}>'.format(self.app_name)

class Info(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), index=True)
    content = db.Column(db.Text)
    author = db.Column(db.String(64))
    create_time = db.Column(db.DateTime, index=True, default=db.func.current_timestamp())
    update_time = db.Column(db.DateTime, index=True, default=db.func.current_timestamp(), onupdate=db.func.current_timestamp())
    status = db.Column(db.Integer, default=0)  # 0: 待审核, 1: 已通过, 2: 已拒绝
    
    def __repr__(self):
        return '<Info {}>'.format(self.title)