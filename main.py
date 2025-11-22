from flask import Flask
from DB import DB_config as db_config
from utils import auth
from routes import content

# 简洁的启动脚本：创建应用、注册蓝图、初始化 DB、启动
app = Flask(__name__)
app.register_blueprint(auth)
app.register_blueprint(content)


if __name__ == '__main__':
    try:
        db_config.init_db()
    except Exception as e:
        # 初始化失败仍记录但允许程序继续以便调试
        import logging
        logging.error('初始化数据库失败: %s', e)
    app.run(debug=True)