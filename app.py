# -*- coding: utf-8 -*-
"""
云南非遗手作数字科普平台
Flask + SQLite 动态网站（免注册，昵称留言 + 点赞 + 管理员后台）
课程：《人工智能通识》综合设计
"""
import os
import sqlite3
from datetime import datetime
from flask import Flask, g, render_template, request, redirect, url_for, session, flash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "feiyi.db")

# 管理员简单口令（演示用，正式部署请改强密码）
ADMIN_PASSWORD = "admin123"

app = Flask(__name__)
app.secret_key = "feiyi-course-demo-2026"


# ---------------- 数据库 ----------------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """建表 + 初始化三种非遗内容（仅首次运行）"""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS heritage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            region TEXT,
            category TEXT,
            history TEXT,
            craft TEXT,
            pattern TEXT,
            image TEXT DEFAULT '',
            likes INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nickname TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """
    )
    # 已有内容则不重复插入
    row = cur.execute("SELECT COUNT(*) AS c FROM heritage").fetchone()
    if row[0] == 0:
        seed = [
            (
                "白族扎染",
                "云南大理喜洲镇周城村",
                "传统印染技艺（第一批国家级非遗，2006）",
                "白族扎染古称“扎缬”“绞缬”，历史可追溯至西汉，距今已有上千年。"
                "大理周城是著名的“白族扎染之乡”，2006 年被列入第一批国家级非物质文化遗产名录。"
                "扎染贯穿白族人一生：婴儿出生外婆送扎染布祈福，婚嫁互赠，亲人离世着扎染素衣。",
                "以棉、麻、丝为坯料，染料为板蓝根（蓝靛）等天然植物，无化学添加。"
                "工序为：绘图制版 → 印花 → 扎花（缝扎结合，扎出疙瘩）→ 浸染 → 漂洗 → 拆花 → 晾晒。"
                "凡扎结处皆原色，其余入染，拆线后蓝底白花，每件纹样独一无二。",
                "现存纹样超 1000 种，遵循“凡图必有意，有意必吉祥”，常见蝴蝶纹、梅花纹、"
                "苍山洱海、花鸟虫鱼等，色调以蓝白为主，如苍山雪、洱海水。",
                "",
                0,
            ),
            (
                "彝族刺绣",
                "云南、四川凉山彝族聚居区",
                "传统美术（国家级非遗）",
                "彝族刺绣以母传女、师传徒的方式世代相传，蕴藏彝族人民的生活方式、风俗习惯、"
                "民间信仰与审美情趣，凝聚民族情感与对美好生活的期许。",
                "以毛料、木棉、麻质平布为底料，绣线用棉线、彩线、丝光绣线、金线；"
                "手法有挑花、贴花、盘花、穿花、锁花、补花。衣领、袖口等易磨损处多用补花、锁花加固，"
                "头帕、胸襟等处多用挑花、刺绣求美观。",
                "纹样以太阳纹、花草纹、火镰纹、蕨草纹、牛羊纹、兽牙纹、羊角纹为主；"
                "色彩以蓝、黑为底，配红、白、青、绿、黄等花纹，艳而不俗、典雅古朴。"
                "多用于头帕、花帽、衣领、衣襟、袖口、腰带、裙边及挎包、香囊等生活用品。",
                "",
                0,
            ),
            (
                "傣族剪纸",
                "云南德宏傣族景颇族自治州芒市",
                "传统美术（第一批国家级非遗，2006；2009 作为中国剪纸子项目入选人类非遗）",
                "傣族剪纸最早源于祭祀仪式所用的纸幡、纸人纸马，后在南传上座部佛教与中原文化影响下"
                "充实发展，广泛用于祭祀、赕佛、丧葬、喜庆及居家装饰。2006 年列入第一批国家级非遗，"
                "2009 年作为“中国剪纸”子项目入选联合国教科文组织人类非物质文化遗产代表作名录。",
                "工具为特制剪刀、刻刀、凿子、锤子。分“剪”与“凿”两种：剪无需稿样随手可剪，"
                "一般可剪 6—8 层纸；凿需按稿样制作，一次可凿十余至五十余层纸。"
                "制品有扎、董、佛幡、挂灯、吊幢、板等，用于佛殿门窗、佛伞、节日彩棚、泼水龙亭。",
                "题材多与南传上座部佛教有关：佛本生故事、民间传说，以及孔雀、大象、狮子、"
                "麒麟、马鹿、游鱼、花卉、佛塔寺庙等。构图大气丰满、造型浑厚概括、图案匀称，"
                "阳纹阴纹兼用，风格粗犷有力又精细传神。",
                "",
                0,
            ),
        ]
        cur.executemany(
            "INSERT INTO heritage (name, region, category, history, craft, pattern, image, likes) "
            "VALUES (?,?,?,?,?,?,?,?)",
            seed,
        )
    conn.commit()
    conn.close()


# ---------------- 路由 ----------------
@app.route("/")
def index():
    db = get_db()
    items = db.execute("SELECT * FROM heritage ORDER BY id").fetchall()
    msgs = db.execute("SELECT * FROM messages ORDER BY id DESC LIMIT 50").fetchall()
    return render_template("index.html", items=items, msgs=msgs)


@app.route("/detail/<int:hid>")
def detail(hid):
    db = get_db()
    item = db.execute("SELECT * FROM heritage WHERE id=?", (hid,)).fetchone()
    return render_template("detail.html", item=item)


@app.route("/like/<int:hid>", methods=["POST"])
def like(hid):
    db = get_db()
    db.execute("UPDATE heritage SET likes = likes + 1 WHERE id=?", (hid,))
    db.commit()
    return redirect(request.referrer or url_for("index"))


@app.route("/message", methods=["POST"])
def leave_message():
    nickname = (request.form.get("nickname") or "").strip()
    content = (request.form.get("content") or "").strip()
    if not nickname or not content:
        flash("昵称和留言内容都不能为空")
        return redirect(url_for("index"))
    db = get_db()
    db.execute(
        "INSERT INTO messages (nickname, content, created_at) VALUES (?,?,?)",
        (nickname, content, datetime.now().strftime("%Y-%m-%d %H:%M")),
    )
    db.commit()
    return redirect(url_for("index"))


# ---------------- 管理员后台 ----------------
@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        if request.form.get("password") == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("admin"))
        flash("管理员口令错误")
    if not session.get("admin"):
        return render_template("login.html")
    db = get_db()
    items = db.execute("SELECT * FROM heritage ORDER BY id").fetchall()
    msgs = db.execute("SELECT * FROM messages ORDER BY id DESC").fetchall()
    return render_template("admin.html", items=items, msgs=msgs)


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("index"))


@app.route("/admin/add", methods=["POST"])
def admin_add():
    if not session.get("admin"):
        return redirect(url_for("admin"))
    db = get_db()
    db.execute(
        "INSERT INTO heritage (name, region, category, history, craft, pattern, image, likes) "
        "VALUES (?,?,?,?,?,?,?,0)",
        (
            request.form.get("name", "").strip(),
            request.form.get("region", "").strip(),
            request.form.get("category", "").strip(),
            request.form.get("history", "").strip(),
            request.form.get("craft", "").strip(),
            request.form.get("pattern", "").strip(),
            request.form.get("image", "").strip(),
        ),
    )
    db.commit()
    return redirect(url_for("admin"))


@app.route("/admin/edit/<int:hid>", methods=["POST"])
def admin_edit(hid):
    if not session.get("admin"):
        return redirect(url_for("admin"))
    db = get_db()
    db.execute(
        "UPDATE heritage SET name=?, region=?, category=?, history=?, craft=?, pattern=?, image=? WHERE id=?",
        (
            request.form.get("name", "").strip(),
            request.form.get("region", "").strip(),
            request.form.get("category", "").strip(),
            request.form.get("history", "").strip(),
            request.form.get("craft", "").strip(),
            request.form.get("pattern", "").strip(),
            request.form.get("image", "").strip(),
            hid,
        ),
    )
    db.commit()
    return redirect(url_for("admin"))


@app.route("/admin/delete/<int:hid>", methods=["POST"])
def admin_delete(hid):
    if not session.get("admin"):
        return redirect(url_for("admin"))
    db = get_db()
    db.execute("DELETE FROM heritage WHERE id=?", (hid,))
    db.commit()
    return redirect(url_for("admin"))


@app.route("/admin/msg_delete/<int:mid>", methods=["POST"])
def admin_msg_delete(mid):
    if not session.get("admin"):
        return redirect(url_for("admin"))
    db = get_db()
    db.execute("DELETE FROM messages WHERE id=?", (mid,))
    db.commit()
    return redirect(url_for("admin"))


# 无论直接运行还是被 gunicorn/平台导入，都先建表并初始化数据
init_db()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
