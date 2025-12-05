from flask import Blueprint, render_template, request, flash, redirect, url_for, session, current_app
from app import db
from app.models import User, Info, SystemSetting
from app.crawler import BaiduNewsCrawler
from flask_login import login_user, logout_user, login_required, current_user
from PIL import Image, ImageDraw, ImageFont
import random
import io
import os

main = Blueprint('main', __name__)



# 上下文处理器，将应用名称传递到所有模板
@main.context_processor
def inject_app_name():
    setting = SystemSetting.query.first()
    app_name = setting.app_name if setting else '政企智能舆情分析报告生成智能体应用系统'
    return dict(app_name=app_name)

# 管理员权限验证装饰器
def admin_required(func):
    @login_required
    def wrapper(*args, **kwargs):
        if not current_user.is_admin():
            flash('没有权限访问该页面')
            return redirect(url_for('main.index'))
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

@main.route('/')
@login_required
def index():
    return render_template('index.html')

@main.route('/login', methods=['GET', 'POST'])
def login():
    # 添加调试信息
    import os
    from flask import current_app
    app_root = current_app.root_path
    template_path = os.path.join(app_root, '..', 'templates', 'login.html')
    print(f"App root path: {app_root}")
    print(f"Template path: {template_path}")
    print(f"Template exists: {os.path.exists(template_path)}")
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        captcha = request.form.get('captcha')
        
        # 验证验证码
        if captcha.lower() != session.get('captcha', '').lower():
            flash('验证码错误')
            return redirect(url_for('main.login'))
        
        user = User.query.filter_by(username=username).first()
        if user is None or not user.check_password(password):
            flash('用户名或密码错误')
            return redirect(url_for('main.login'))
        
        login_user(user)
        return redirect(url_for('main.index'))
    return render_template('login.html')

@main.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if password != confirm_password:
            flash('两次输入的密码不一致')
            return redirect(url_for('main.register'))
            
        user = User.query.filter_by(username=username).first()
        if user:
            flash('用户名已存在')
            return redirect(url_for('main.register'))
            
        user = User.query.filter_by(email=email).first()
        if user:
            flash('邮箱已被注册')
            return redirect(url_for('main.register'))
            
        new_user = User(username=username, email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        
        flash('注册成功，请登录')
        return redirect(url_for('main.login'))
    return render_template('register.html')

@main.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.login'))

# 后台管理相关路由
@main.route('/admin')
@admin_required
def admin_index():
    total_users = User.query.count()
    total_infos = Info.query.count()
    total_admins = User.query.filter_by(role=1).count()
    return render_template('admin/index.html', total_users=total_users, total_infos=total_infos, total_admins=total_admins)

@main.route('/admin/user/list')
@admin_required
def admin_user_list():
    users = User.query.all()
    return render_template('admin/user_list.html', users=users)

@main.route('/admin/user/add', methods=['GET', 'POST'])
@admin_required
def admin_user_add():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        role = int(request.form.get('role', 0))
        
        user = User.query.filter_by(username=username).first()
        if user:
            flash('用户名已存在')
            return redirect(url_for('main.admin_user_add'))
            
        user = User.query.filter_by(email=email).first()
        if user:
            flash('邮箱已被注册')
            return redirect(url_for('main.admin_user_add'))
            
        new_user = User(username=username, email=email, role=role)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        
        flash('用户添加成功')
        return redirect(url_for('main.admin_user_list'))
    return render_template('admin/user_add.html')

@main.route('/admin/user/edit/<int:id>', methods=['GET', 'POST'])
@admin_required
def admin_user_edit(id):
    user = User.query.get_or_404(id)
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        role = int(request.form.get('role', 0))
        password = request.form.get('password')
        
        # 检查用户名是否已被其他用户使用
        existing_user = User.query.filter(User.username == username, User.id != id).first()
        if existing_user:
            flash('用户名已存在')
            return redirect(url_for('main.admin_user_edit', id=id))
            
        # 检查邮箱是否已被其他用户使用
        existing_user = User.query.filter(User.email == email, User.id != id).first()
        if existing_user:
            flash('邮箱已被注册')
            return redirect(url_for('main.admin_user_edit', id=id))
            
        user.username = username
        user.email = email
        user.role = role
        
        # 如果提供了新密码，则更新密码
        if password:
            user.set_password(password)
            
        db.session.commit()
        flash('用户信息更新成功')
        return redirect(url_for('main.admin_user_list'))
    return render_template('admin/user_edit.html', user=user)

@main.route('/admin/user/delete/<int:id>')
@admin_required
def admin_user_delete(id):
    user = User.query.get_or_404(id)
    db.session.delete(user)
    db.session.commit()
    flash('用户已删除')
    return redirect(url_for('main.admin_user_list'))

@main.route('/admin/role/list')
@admin_required
def admin_role_list():
    # 目前只有两个角色，直接返回角色列表
    roles = [
        {'id': 0, 'name': '普通用户', 'description': '登录后可以看到数据报表和最新的报告'},
        {'id': 1, 'name': '管理员', 'description': '有所有功能的权限'}
    ]
    return render_template('admin/role_list.html', roles=roles)

@main.route('/admin/system/setting', methods=['GET', 'POST'])
@admin_required
def admin_system_setting():
    # 获取或创建系统设置
    setting = SystemSetting.query.first()
    if not setting:
        setting = SystemSetting()
        db.session.add(setting)
        db.session.commit()
    
    if request.method == 'POST':
        app_name = request.form.get('app_name')
        logo_url = request.form.get('logo_url')
        
        setting.app_name = app_name
        setting.logo_url = logo_url
        db.session.commit()
        
        flash('系统设置已更新')
        return redirect(url_for('main.admin_system_setting'))
    
    return render_template('admin/system_setting.html', setting=setting)

@main.route('/captcha')
def captcha():
    # 生成4位随机验证码
    code = ''.join(random.choices('0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ', k=4))
    
    # 存储验证码到会话
    session['captcha'] = code
    
    # 创建验证码图片
    width, height = 120, 38
    image = Image.new('RGB', (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(image)
    
    # 设置字体
    try:
        font = ImageFont.truetype('arial.ttf', 20)
    except:
        font = ImageFont.load_default()
    
    # 绘制验证码
    for i, char in enumerate(code):
        x = 10 + i * 25
        y = random.randint(5, 10)
        draw.text((x, y), char, fill=(random.randint(0, 100), random.randint(0, 100), random.randint(0, 100)), font=font)
    
    # 添加干扰线
    for _ in range(5):
        x1 = random.randint(0, width)
        y1 = random.randint(0, height)
        x2 = random.randint(0, width)
        y2 = random.randint(0, height)
        draw.line([(x1, y1), (x2, y2)], fill=(random.randint(0, 200), random.randint(0, 200), random.randint(0, 200)), width=1)
    
    # 添加干扰点
    for _ in range(30):
        x = random.randint(0, width)
        y = random.randint(0, height)
        draw.point((x, y), fill=(random.randint(0, 200), random.randint(0, 200), random.randint(0, 200)))
    
    # 保存到内存
    buffer = io.BytesIO()
    image.save(buffer, format='PNG')
    buffer.seek(0)
    
    # 返回响应
    from flask import send_file
    return send_file(buffer, mimetype='image/png')

@main.route('/info/list')
@login_required
def info_list():
    infos = Info.query.all()
    return render_template('info_list.html', infos=infos)

@main.route('/info/add')
@login_required
def info_add():
    return render_template('info_add.html')

@main.route('/info/detail/<int:id>')
@login_required
def info_detail(id):
    info = Info.query.get_or_404(id)
    return render_template('info_detail.html', info=info)

@main.route('/info/edit/<int:id>')
@login_required
def info_edit(id):
    info = Info.query.get_or_404(id)
    return render_template('info_edit.html', info=info)

@main.route('/info/delete/<int:id>')
@login_required
def info_delete(id):
    info = Info.query.get_or_404(id)
    db.session.delete(info)
    db.session.commit()
    flash('信息已删除')
    return redirect(url_for('main.info_list'))


@main.route('/news/crawl', methods=['GET', 'POST'])
@login_required
def news_crawl():
    """百度资讯抓取页面"""
    if request.method == 'POST':
        keyword = request.form.get('keyword', '')
        if not keyword:
            flash('请输入要抓取的关键字')
            return render_template('news_crawl.html')
        
        try:
            # 初始化爬虫
            crawler = BaiduNewsCrawler()
            # 抓取新闻
            news_list = crawler.fetch_news(keyword)
            
            if not news_list:
                flash('未抓取到任何新闻数据')
            else:
                flash(f'成功抓取到 {len(news_list)} 条新闻')
            
            return render_template('news_crawl.html', news_list=news_list, keyword=keyword)
        except Exception as e:
            flash(f'抓取新闻时出错: {str(e)}')
            return render_template('news_crawl.html', keyword=keyword)
    
    return render_template('news_crawl.html')