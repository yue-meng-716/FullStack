from flask import Blueprint, render_template, request, redirect, url_for
from DB import DB_config as db_config
import logging

auth = Blueprint('auth', __name__)


@auth.route('/')
def index():
    return render_template('login.html')


@auth.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')
    if not username or not password:
        return render_template('login.html', message='用户名或密码不能为空')

    # 记录匿名化的登录尝试（使用用户名的哈希前缀），避免输出真实用户名
    try:
        anon = db_config.anonymize_username(username)
        logging.info('登录尝试: user_hash=%s', anon)
    except Exception:
        logging.info('登录尝试: user_hash=')

    # 检查用户是否存在（使用 db_config 抽象以兼容 MySQL / SQLite）
    try:
        exists = db_config.user_exists(username)
    except Exception as e:
        logging.error('数据库查询错误: %s', e)
        return render_template('login.html', message='数据库错误，请稍后重试')

    if exists:
        # 用户存在 -> 尝试验证密码
        try:
            valid = db_config.verify_user(username, password)
        except Exception as e:
            logging.error('验证时数据库错误: %s', e)
            return render_template('login.html', message='验证时数据库错误，请稍后重试')

        if valid:
            logging.info('登录成功: user_hash=%s', db_config.anonymize_username(username))
            return redirect(url_for('content.dashboard'))
        else:
            logging.info('登录失败（密码错误）: user_hash=%s', db_config.anonymize_username(username))
            return render_template('login.html', message='密码错误')
    else:
        # 用户不存在 -> 创建新用户
        try:
            success, reason = db_config.add_user(username, password)
        except Exception as e:
            logging.error('创建用户时数据库错误: %s', e)
            return render_template('login.html', message='创建用户时数据库错误，请稍后重试')

        if success:
            logging.info('用户创建成功: user_hash=%s', db_config.anonymize_username(username))
            return redirect(url_for('content.dashboard'))
        else:
            logging.info('用户创建失败: reason=%s, user_hash=%s', reason, db_config.anonymize_username(username))
            return render_template('login.html', message='未能添加用户')


@auth.route('/result')
def result():
    return render_template('result.html')
