# backend/routes/admin.py
import json
from flask import Blueprint, request, render_template, redirect, url_for, session, abort
from config import Config
from core.db import get_all_sites, get_site_by_id, create_or_update_site, delete_site

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# ---------- 全局前置检查 ----------
@admin_bp.before_request
def check_admin_enabled():
    """如果上传功能全局关闭，则拒绝所有后台访问（包括登录页）"""
    if not Config.is_upload_enabled():
        abort(404)  # 返回 404，不暴露任何信息

# 从配置读取管理员用户名和密码（静态，从 .env 读取）
ADMIN_USERNAME = Config.ADMIN_USERNAME
ADMIN_PASSWORD = Config.ADMIN_PASSWORD

# ---------- 登录认证 ----------
@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            return redirect(url_for('admin.site_list'))
        else:
            return render_template('login.html', error='用户名或密码错误')
    return render_template('login.html')

@admin_bp.route('/logout')
def logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('admin.login'))

def login_required(func):
    from functools import wraps
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin.login'))
        return func(*args, **kwargs)
    return wrapper

# ---------- 站点列表 ----------
@admin_bp.route('/sites')
@login_required
def site_list():
    sites = get_all_sites()
    return render_template('admin/site_list.html', sites=sites)

# ---------- 站点详情 & 编辑 ----------
@admin_bp.route('/site/<int:site_id>', methods=['GET', 'POST'])
@login_required
def site_detail(site_id):
    site = get_site_by_id(site_id)
    if not site:
        return '站点不存在', 404
    if request.method == 'POST':
        # 编辑操作也依赖上传开关（虽然全局已拦截，但保留二次校验）
        if not Config.is_upload_enabled():
            return "编辑功能已禁用，请联系管理员修改 dynamic_config.yaml 中的 UPLOAD_ENABLED 为 true。", 403
        name = request.form.get('name')
        pages_json_str = request.form.get('pages_json')
        try:
            pages_json = json.loads(pages_json_str)
            if not isinstance(pages_json, list):
                raise ValueError('pages_json must be a list')
            create_or_update_site(site['domain'], name, pages_json)
            return redirect(url_for('admin.site_list'))
        except Exception as e:
            return render_template('admin/site_detail.html', site=site, error=f'JSON解析失败: {e}')
    return render_template('admin/site_detail.html', site=site)

# ---------- 删除站点 ----------
@admin_bp.route('/site/<int:site_id>/delete', methods=['POST'])
@login_required
def delete_site_route(site_id):
    if not Config.is_upload_enabled():
        return "删除功能已禁用，请联系管理员修改 dynamic_config.yaml 中的 UPLOAD_ENABLED 为 true。", 403
    delete_site(site_id)
    return redirect(url_for('admin.site_list'))

# ---------- 上传地图 ----------
@admin_bp.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if request.method == 'POST':
        if not Config.is_upload_enabled():
            return "上传功能已禁用，请联系管理员修改 dynamic_config.yaml 中的 UPLOAD_ENABLED 为 true。", 403
        domain = request.form.get('domain')
        name = request.form.get('name', domain)
        file = request.files.get('file')
        if not domain or not file:
            return '缺少域名或文件', 400
        try:
            data = json.load(file)
            pages = data.get('pages')
            if not isinstance(pages, list):
                raise ValueError('pages must be a list')
            for page in pages:
                if 'url' not in page:
                    raise ValueError('Each page must have a "url" field')
            create_or_update_site(domain, name, pages)
            return redirect(url_for('admin.site_list'))
        except Exception as e:
            return f'上传失败: {e}', 400
    return render_template('admin/upload.html')