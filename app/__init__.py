from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
import os

# 创建数据库实例
db = SQLAlchemy()
migrate = Migrate()
login = LoginManager()
login.login_view = 'main.login'

def create_app():
    # 创建Flask应用实例
    import os
    app = Flask(__name__, 
                template_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'templates'),
                static_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'static'))
    
    # 加载配置
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or 'you-will-never-guess'
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL') or 'sqlite:///' + os.path.join(app.root_path, 'app.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # 初始化数据库、迁移工具和登录管理器
    db.init_app(app)
    migrate.init_app(app, db)
    login.init_app(app)
    
    # 导入并注册蓝图
    from app.routes import main
    app.register_blueprint(main)
    
    # 添加用户加载器函数
    from app.models import User, SystemSetting
    @login.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    
    
    return app