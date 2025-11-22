import os
import hashlib
import logging
from werkzeug.security import generate_password_hash, check_password_hash
from typing import Any, Sequence, Mapping, cast

# 尝试导入 MySQL，如果不可用则回退到 sqlite3，保证在没有 mysql-connector 的环境下也能运行以便前端样式调试
USE_MYSQL = True
try:
	import mysql.connector
	from mysql.connector import errorcode
except Exception:
	USE_MYSQL = False
	import sqlite3


ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
SQLITE_PATH = os.path.join(ROOT_DIR, 'data.db')


def init_db(host='localhost', user='root', password='1234', database='login_db'):
	"""初始化数据库（MySQL 或 SQLite 回退）。"""
	if USE_MYSQL:
		try:
			cnx = mysql.connector.connect(host=host, user=user, password=password)
		except mysql.connector.Error as err:
			raise RuntimeError(f"无法连接到 MySQL: {err}")

		cursor = cnx.cursor()
		try:
			cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{database}` DEFAULT CHARACTER SET 'utf8mb4'")
		except mysql.connector.Error as err:
			cursor.close()
			cnx.close()
			raise

		cursor.close()
		cnx.close()

		cnx = mysql.connector.connect(host=host, user=user, password=password, database=database)
		cursor = cnx.cursor()
		table_sql = (
			"CREATE TABLE IF NOT EXISTS `login` ("
			"`id` INT NOT NULL AUTO_INCREMENT,"
			"`username` VARCHAR(255) NOT NULL,"
			"`password` VARCHAR(255) NOT NULL,"
			"PRIMARY KEY (`id`),"
			"UNIQUE KEY `uniq_username` (`username`)"
			") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;"
		)
		cursor.execute(table_sql)
		# 创建 notes 表用于存放笔记
		notes_sql = (
			"CREATE TABLE IF NOT EXISTS `notes` ("
			"`id` INT NOT NULL AUTO_INCREMENT,"
			"`title` VARCHAR(255) NOT NULL,"
			"`content` TEXT NOT NULL,"
			"`created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,"
			"PRIMARY KEY (`id`)"
			") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;"
		)
		cursor.execute(notes_sql)
		cnx.commit()
		cursor.close()
		cnx.close()
	else:
		# sqlite 初始化
		conn = sqlite3.connect(SQLITE_PATH)
		cur = conn.cursor()
		cur.execute(
			"""
			CREATE TABLE IF NOT EXISTS login (
				id INTEGER PRIMARY KEY AUTOINCREMENT,
				username TEXT NOT NULL UNIQUE,
				password TEXT NOT NULL
			);
			"""
		)
		conn.commit()
		# sqlite: 创建 notes 表
		cur.execute(
			"""
			CREATE TABLE IF NOT EXISTS notes (
			    id INTEGER PRIMARY KEY AUTOINCREMENT,
			    title TEXT NOT NULL,
			    content TEXT NOT NULL,
			    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
			);
			"""
		)
		conn.commit()
		cur.close()
		conn.close()


def get_connection(host='localhost', user='root', password='1234', database='login_db'):
	"""返回数据库连接对象；MySQL 返回 mysql.connector 连接，SQLite 返回 sqlite3 连接。"""
	if USE_MYSQL:
		return mysql.connector.connect(host=host, user=user, password=password, database=database)
	else:
		return sqlite3.connect(SQLITE_PATH)


def user_exists(username, **kwargs):
	"""检查用户是否存在，返回 True/False。"""
	if USE_MYSQL:
		conn = get_connection(**kwargs)
		cur = conn.cursor()
		cur.execute("SELECT id FROM login WHERE username=%s", (username,))
		row = cur.fetchone()
		cur.close()
		conn.close()
		return bool(row)
	else:
		conn = get_connection()
		cur = conn.cursor()
		cur.execute("SELECT id FROM login WHERE username=?", (username,))
		row = cur.fetchone()
		cur.close()
		conn.close()
		return bool(row)


def add_user(username, raw_password, host='localhost', user='root', password='1234', database='login_db'):
	"""添加用户，重复用户名不添加。返回 (success(bool), reason(str))."""
	if not username or not raw_password:
		return False, 'invalid'

	hashed = generate_password_hash(raw_password)

	if USE_MYSQL:
		conn = get_connection(host=host, user=user, password=password, database=database)
		cur = conn.cursor()
		try:
			cur.execute("SELECT id FROM login WHERE username=%s", (username,))
			if cur.fetchone():
				return False, 'exists'
			cur.execute("INSERT INTO login (username, password) VALUES (%s, %s)", (username, hashed))
			conn.commit()
			return True, 'created'
		finally:
			cur.close()
			conn.close()
	else:
		conn = get_connection()
		cur = conn.cursor()
		try:
			cur.execute("SELECT id FROM login WHERE username=?", (username,))
			if cur.fetchone():
				return False, 'exists'
			cur.execute("INSERT INTO login (username, password) VALUES (?, ?)", (username, hashed))
			conn.commit()
			return True, 'created'
		finally:
			cur.close()
			conn.close()


def verify_user(username, raw_password, host='localhost', user='root', password='1234', database='login_db'):
	"""验证用户名/密码是否匹配（用于登录验证）。返回 True/False。"""
	if USE_MYSQL:
		conn = get_connection(host=host, user=user, password=password, database=database)
		cur = conn.cursor()
		try:
			cur.execute("SELECT password FROM login WHERE username=%s", (username,))
			row = cur.fetchone()
			if not row:
				return False
			# row may be a sequence (tuple) or a mapping-like row; normalize safely
			if hasattr(row, 'keys'):
				mapping = cast(Mapping[str, Any], row)
				try:
					val = next(iter(mapping.values()))
				except StopIteration:
					val = ''
			else:
				seq = cast(Sequence[Any], row)
				val = seq[0] if len(seq) > 0 else ''
			stored_hash = str(val)
			return check_password_hash(stored_hash, raw_password)
		finally:
			cur.close()
			conn.close()
	else:
		conn = get_connection()
		cur = conn.cursor()
		try:
			cur.execute("SELECT password FROM login WHERE username=?", (username,))
			row = cur.fetchone()
			if not row:
				return False
			# sqlite returns sequence; but keep same normalization for safety
			if hasattr(row, 'keys'):
				mapping = cast(Mapping[str, Any], row)
				try:
					val = next(iter(mapping.values()))
				except StopIteration:
					val = ''
			else:
				seq = cast(Sequence[Any], row)
				val = seq[0] if len(seq) > 0 else ''
			stored_hash = str(val)
			return check_password_hash(stored_hash, raw_password)
		finally:
			cur.close()
			conn.close()


def anonymize_username(username: str) -> str:
	"""返回用户名的不可逆匿名标识（前 8 个 hex 字符），用于日志中避免泄露真实用户名。"""
	if not username:
		return ''
	h = hashlib.sha256(username.encode('utf-8')).hexdigest()
	return h[:8]

