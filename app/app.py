import secrets
import os
import smtplib
from random import random, choice
from flask import Flask, render_template, request, redirect, flash
from flask_login import LoginManager, current_user, login_user, logout_user, login_required
from flask_migrate import Migrate
from models import db, Task, User
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from sqlalchemy.exc import NoResultFound, MultipleResultsFound


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://db_user:db_password@localhost/app_db"
app.secret_key = os.environ.get("SECRET_KEY",secrets.token_hex(32))
db.init_app(app)
Migrate(app, db)


login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.login_message = "ログインが必要です。"
login_manager.init_app(app)

MAIL_SERVER = os.environ.get("MAIL_SERVER", "localhost")
MAIL_PORT = int(os.environ.get("MAIL_PORT", "1025"))
MAIL_USE_TLS = os.environ.get("MAIL_USE_TLS", "0") == "1"
MAIL_USERNAME = os.environ.get("MAIL_USERNAME")
MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD")
MAIL_FROM = os.environ.get("MAIL_FROM", "noreply@todo.local")




@login_manager.user_loader
def load_user(id):
    return User.query.get(id)


def send_email_task(email: str, subject: str, message_text: str):
    message = MIMEMultipart()
    message["Subject"] = subject
    message["From"] = MAIL_FROM
    message["To"] = email
    message.attach(MIMEText(message_text))
    try:
        with smtplib.SMTP(MAIL_SERVER,MAIL_PORT) as server:
            if MAIL_USE_TLS:
                server.starttls()
            if MAIL_USERNAME:
                server.login(MAIL_USERNAME, MAIL_PASSWORD)
            server.send_message(message)
    except Exception as e:
        app.logger.error(f"メール送信に失敗しました: {e}")



@app.route("/")
@login_required
def index():
    href_url = "?"
    search_parameter = request.args.get("search")
    color_parameter = request.args.get("color")
    sort_parameter = request.args.get("sort")

    if sort_parameter == "task":
        sort_title = "タスク名"
        my_tasks = Task.query.filter_by(user=current_user, pin=False, is_deleted=False).order_by(Task.name)
        pin_tasks = Task.query.filter_by(user=current_user, pin=True, is_deleted=False).order_by(Task.name)

    elif sort_parameter == "deadline":
        sort_title = "締切期限"
        my_tasks = Task.query.filter_by(user=current_user, pin=False, is_deleted=False).order_by(Task.deadline)
        pin_tasks = Task.query.filter_by(user=current_user, pin=True, is_deleted=False).order_by(Task.deadline)

    elif sort_parameter == "created_at":
        sort_title = "作成日時"
        my_tasks = Task.query.filter_by(user=current_user, pin=False, is_deleted=False).order_by(Task.created_at)
        pin_tasks = Task.query.filter_by(user=current_user, pin=True, is_deleted=False).order_by(Task.created_at)

    elif sort_parameter == "task_color":
        sort_title = "タスクカラー"
        my_tasks = Task.query.filter_by(user=current_user, pin=False, is_deleted=False).order_by(Task.color)
        pin_tasks = Task.query.filter_by(user=current_user, pin=True, is_deleted=False).order_by(Task.color)

    else:
        sort_title = "並び替え"
        my_tasks = Task.query.filter_by(user=current_user, pin=False, is_deleted=False)
        pin_tasks = Task.query.filter_by(user=current_user, pin=True, is_deleted=False)

    if color_parameter:
        href_url += "color=" + color_parameter + "&"
        color_parameter = "#" + color_parameter
        my_tasks = my_tasks.filter(Task.color == color_parameter)
        pin_tasks = pin_tasks.filter(Task.color == color_parameter)

    if search_parameter:
        href_url += "search=" + search_parameter + "&"
        my_tasks = my_tasks.filter(Task.name.contains(search_parameter))
        pin_tasks = pin_tasks.filter(Task.name.contains(search_parameter))

    return render_template("index.html", title="ホーム", href_url=href_url, sort_title=sort_title, my_tasks=my_tasks, pin_tasks=pin_tasks)


@app.route("/share_tasks")
@login_required
def share_tasks():
    href_url = "/share_tasks?"
    search_parameter = request.args.get("search")
    sort_name = request.args.get("sort")

    if sort_name == "task":
        sort_title = "タスク名"
        shared_tasks = Task.query.filter((Task.user != current_user) & Task.is_shared & (Task.is_deleted == False)).order_by(Task.name)

    elif sort_name == "deadline":
        sort_title = "締切期限"
        shared_tasks = Task.query.filter((Task.user != current_user) & Task.is_shared & (Task.is_deleted == False)).order_by(Task.deadline)

    elif sort_name == "created_at":
        sort_title = "作成日時"
        shared_tasks = Task.query.filter((Task.user != current_user) & Task.is_shared & (Task.is_deleted == False)).order_by(Task.created_at)

    else:
        sort_title = "並び替え"
        shared_tasks = Task.query.filter((Task.user != current_user) & Task.is_shared & (Task.is_deleted == False))

    if search_parameter:
        href_url += "search=" + search_parameter + "&"
        shared_tasks = shared_tasks.filter(Task.name.contains(search_parameter))

    return render_template("share_tasks.html", title="共有タスク一覧", href_url=href_url, sort_title=sort_title, shared_tasks=shared_tasks)


@app.route("/deleted_tasks")
@login_required
def deleted_tasks():
    href_url = "/deleted_tasks?"
    search_parameter = request.args.get("search")
    color_parameter = request.args.get("color")
    sort_parameter = request.args.get("sort")

    if sort_parameter == "task":
        sort_title = "タスク名"
        my_tasks = Task.query.filter_by(user=current_user, is_deleted=True).order_by(Task.name)

    elif sort_parameter == "deadline":
        sort_title = "締切期限"
        my_tasks = Task.query.filter_by(user=current_user, is_deleted=True).order_by(Task.deadline)

    elif sort_parameter == "created_at":
        sort_title = "作成日時"
        my_tasks = Task.query.filter_by(user=current_user, is_deleted=True).order_by(Task.created_at)

    elif sort_parameter == "task_color":
        sort_title = "タスクカラー"
        my_tasks = Task.query.filter_by(user=current_user, is_deleted=True).order_by(Task.color)

    else:
        sort_title = "並び替え"
        my_tasks = Task.query.filter_by(user=current_user, is_deleted=True)

    if color_parameter:
        href_url += "color=" + color_parameter + "&"
        color_parameter = "#" + color_parameter
        my_tasks = my_tasks.filter(Task.color == color_parameter)

    if search_parameter:
        href_url += "search=" + search_parameter + "&"
        my_tasks = my_tasks.filter(Task.name.contains(search_parameter))

    return render_template("deleted_tasks.html", title="削除済タスク", href_url=href_url, sort_title=sort_title, my_tasks=my_tasks)


@app.route("/create", methods=["POST"])
@login_required
def create():
    task = Task(
        user=current_user,
        name=request.form["name"],
        deadline=request.form["deadline"],
        pin=request.form.get("is_pin") is not None,
        color=request.form["color"],
        is_shared=request.form.get("is_shared") is not None
    )
    db.session.add(task)
    db.session.commit()
    return redirect("/")


@app.route("/restore/<int:id>", methods=["GET"])
@login_required
def restore(id):
    task = Task.query.get(id)

    if task is None or task.user != current_user:
        flash("存在しないタスクです。")
        return redirect("/")

    task.is_deleted = False
    db.session.commit()
    return redirect("/")


@app.route("/update/<int:id>", methods=["POST"])
@login_required
def update(id):
    task = Task.query.get(id)

    if task is None or task.user != current_user:
        flash("存在しないタスクです。")
        return redirect("/")

    task.name = request.form["name"]
    task.deadline = request.form["deadline"]
    task.color = request.form["color"]
    task.pin = (request.form.get("is_pin") is not None)
    task.is_shared = (request.form.get("is_shared") is not None)
    db.session.commit()
    return redirect("/")


@app.route("/delete/<int:id>", methods=["POST"])
@login_required
def delete(id):
    task = Task.query.get(id)

    if task is None or task.user != current_user:
        flash("存在しないタスクです。")
        return redirect("/")

    if task.is_deleted:
        db.session.delete(task)
    else:
        task.is_deleted = True

    db.session.commit()
    return redirect("/")


@app.route("/multiple_delete/", methods=["POST"])
@login_required
def multiple_delete():
    task_id_list = request.form.getlist("tasks[]")

    for task_id in task_id_list:
        try:
            task = Task.query.get(task_id)

            if task is None or task.user != current_user:
                continue

            if task.is_deleted:
                db.session.delete(task)
            else:
                task.is_deleted = True

        except Exception:
            pass

    db.session.commit()
    return redirect("/")


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect("/")

    if request.method == "GET":
        return render_template("register.html", title="ユーザー登録")

    else:
        if (request.form['id'] == "" or request.form['email'] == "" or request.form['password'] == "" or request.form['lastname'] == "" or request.form['firstname'] == ""):
            flash("入力されていない項目があります。")
            return redirect("/register")

        try:
            user = User.query.filter_by(email=request.form['email'].lower()).one_or_none()
        except MultipleResultsFound:
            flash("エラーが発生しました。")
            return redirect("/register")

        if user:
            if user.is_verified:
                flash("このメールアドレスは既に登録されています。")
                return redirect("/login")
            else:
                db.session.delete(user)
                db.session.flush()

        if User.query.get(request.form["id"]) is not None:
            flash("そのユーザー名は既に利用されています。")
            return redirect("/register")


        mail_verify_token = secrets.token_urlsafe(64)
        generate_url = "http://localhost:5000/verify_email?token=" + mail_verify_token

        user = User(
            email=request.form["email"].lower(),
            id=request.form["id"],
            password=request.form["password"],
            lastname=request.form["lastname"],
            firstname=request.form["firstname"],
            mail_verify_token=mail_verify_token
        )
        db.session.add(user)
        db.session.commit()

        send_email_task(request.form["email"], "Todoリスト メールアドレスの確認", f"ToDoリストアプリのご利用ありがとうございます。\nメールアドレスの有効性を確認するために発行されたリンクをクリックして認証してください。\n\n{generate_url}")
        flash("確認メールを送信しました。メール内のリンクから認証してください")
        return redirect("/login")


@app.route("/password_reset", methods=["GET", "POST"])
def reset_password():
    if current_user.is_authenticated:
        return redirect("/")

    if request.method == "GET" and not request.args:
        return render_template("password_reset.html", title="パスワードの再設定")

    elif request.method == "GET" and request.args.get("token"):
        pw_reset_token = request.args.get("token")

        try:
            user = User.query.filter_by(last_pw_reset_token=pw_reset_token, token_is_used=False).one_or_none()
        except MultipleResultsFound:
            flash("エラーが発生しました。")
            return render_template("password_reset.html", title="パスワードの再設定")

        if user is None:
            return redirect("/login")

        return render_template("change_password.html", title="パスワードの再設定", token=pw_reset_token)

    elif request.method == "POST" and not request.args:
        try:
            user = User.query.filter_by(email=request.form["email"].lower(), is_verified=True).one_or_none()
        except MultipleResultsFound:
            flash("エラーが発生しました。")
            return render_template("password_reset.html", title="パスワードの再設定")

        if user is None:
            flash("このメールアドレスは登録されていません。")
            return render_template("password_reset.html", title="パスワードの再設定")

        url_safe = secrets.token_urlsafe(64)
        generate_url = "http://localhost:5000/password_reset?token=" + url_safe

        user.last_pw_reset_token = url_safe
        db.session.commit()

        send_email_task(request.form["email"], "ToDoアプリ パスワードの再設定", f"ToDoリストアプリのご利用ありがとうございます。\nパスワードの再設定用リンクが発行されました。\n\n{generate_url}\n\nURLにアクセスしてパスワードを再設定してください。")
        flash("入力されたメールアドレスに再設定用リンクのメールを送信しました。")
        return redirect("/login")

    elif request.method == "POST" and request.args.get("token"):
        pw_reset_token = request.args.get("token")

        if request.form['new-password'] == "" or request.form['new-password-check'] == "":
            flash("入力されていない欄があります。")
            return render_template("change_password.html", title="パスワードの再設定", token=pw_reset_token)

        if request.form['new-password'] != request.form['new-password-check']:
            flash("入力されたパスワードが一致しません。")
            return render_template("change_password.html", title="パスワードの再設定", token=pw_reset_token)

        try:
            user = User.query.filter_by(last_pw_reset_token=pw_reset_token, token_is_used=False).one_or_none()
        except MultipleResultsFound:
            flash("エラーが発生しました。")
            return render_template("password_reset.html", title="パスワードの再設定")

        if user is None:
            return redirect("/login")

        user.password = request.form['new-password']
        user.token_is_used = True
        db.session.commit()
        flash("パスワードを再設定しました。")
        return redirect("/login")

    else:
        return redirect("/login")


@app.route("/verify_email")
def verify():
    if request.method == "GET" and request.args.get("token"):
        token = request.args.get("token")

        try:
            user = User.query.filter_by(mail_verify_token=token, is_verified=False).one()
        except NoResultFound:
            flash("このリンクは無効です。認証済みの場合はログインしてください。")
            return redirect("/login")
        except MultipleResultsFound:
            flash("エラーが発生しました。")
            return redirect("/register")

        user.is_verified = True
        db.session.commit()
        flash("メールアドレスの認証が完了しました。ログインしてみましょう。")
        return redirect("/login")

    else:
        return redirect("/login")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect("/")

    if request.method == "GET":
        return render_template("login.html", title="ログイン")

    else:
        user = User.query.get(request.form['id'])
        if user and user.verify_password(request.form["password"]):
            if not user.is_verified:
                flash("メールアドレスの認証を行ってください。")
                return redirect("/login")

            login_user(user)
            return redirect("/")
        else:
            flash("ユーザIDかパスワードが誤っています")
            return redirect("/login")


@app.route("/logout")
def logout():
    logout_user()
    return redirect("/login")


@app.route("/mypage", methods=["GET"])
def mypage():
    user_data = {
        "lastname": current_user.lastname,
        "firstname": current_user.firstname,
        "email": current_user.email,
        "id": current_user.id,
    }
    return render_template("mypage.html", title="マイページ", user_data=user_data)


@app.route("/edit", methods=["post"])
@login_required
def edit_user():
    user = User.query.get(current_user.id)

    if user.lastname != request.form["lastname"]:
        user.lastname = request.form["lastname"]

    if user.firstname != request.form["firstname"]:
        user.firstname = request.form["firstname"]

    if user.email != request.form["email"].lower():
        try:
            email = User.query.filter_by(email=request.form['email'].lower()).one_or_none()
        except MultipleResultsFound:
            flash("エラーが発生しました。")
            return redirect("/mypage")

        if email:
            flash("このメールアドレスは既に登録されています。")
            return redirect("/mypage")

        user.email = request.form["email"].lower()
        user.is_verified = False
        user.mail_verify_token = mail_verify_token = secrets.token_urlsafe(64)

        generate_url = "http://localhost:5000/verify_email?token=" + mail_verify_token
        send_email_task(request.form["email"], "Todoリスト メールアドレスの確認", f"ToDoリストアプリのご利用ありがとうございます。\nメールアドレスの有効性を確認するために発行されたリンクをクリックして認証してください。\n\n{generate_url}")

    # ここで一度保存
    db.session.commit()

    if user.id != request.form["id"]:
        new_user_id = request.form["id"]

        if User.query.get(new_user_id):  # 新しいIDの存在チェック
            flash("入力されたユーザーIDは既に使用されています。")
            return

        user.id = new_user_id
        db.session.commit()

        logout_user()
        user = User.query.get(new_user_id)
        login_user(user)

    flash("変更が保存されました。")
    return redirect("/mypage")


@app.route("/change_password", methods=["POST"])
def change_password():
    user = User.query.get(current_user.id)
    if not (user and user.verify_password(request.form["current_password"])):
        flash("現在のパスワードが正しくありません。")
        return redirect("/mypage")

    if request.form["new_password"] != request.form["confirm_new_password"]:
        flash("新しいパスワードと再度入力されたパスワードが一致していません。")
        return redirect("/mypage")

    user.password = request.form["new_password"]
    db.session.commit()
    flash("パスワードが変更されました。")
    return redirect("/mypage")


@app.route("/deactivate", methods=["POST"])
def deactivate():
    is_confirm = request.form.get("is_confirm") is not None
    if not is_confirm:
        flash("チェックボックスを選択してください。")
        return redirect("/mypage")

    user = User.query.get(current_user.id)
    if not (user and user.verify_password(request.form["confirm_password"])):
        flash("現在のパスワードが正しくありません。")
        return redirect("/mypage")

    tasks = Task.query.filter_by(user_id=user.id).all()
    for task in tasks:
        db.session.delete(task)
    db.session.delete(user)
    db.session.commit()
    flash("アカウントが正常に削除されました。", "success")
    return redirect("/register")


@app.route("/rand")
def rand():
    r = random()

    if r < 0.3:
        text = "smaller"
    elif r <= 0.7:
        text = "medium"
    else:
        text = "larger"

    return f"{r=:.3f} {text}"


@app.route("/template")
def template():
    return render_template("template.html", greeting="hello", title="あいさつ")


@app.route("/template_list")
def template_list():
    students = [f"2xG2{n:03d}" for n in range(1, 101)]
    return render_template("template_list.html", students=students, title="学生番号リスト")


@app.route("/template_dict")
def template_dict():
    students = {}
    for n in range(1, 101):
        students[f"2xG2{n:03d}"] = choice(["A", "B", "C"])

    return render_template("template_dict.html", classes=["A", "C"], students=students, title="学生ごとのクラス分け")
