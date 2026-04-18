from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    login_required,
    logout_user,
    current_user,
)
from werkzeug.security import generate_password_hash, check_password_hash
from flask import send_from_directory


app = Flask(__name__)
app.config["SECRET_KEY"] = "mahmoud_2026_safe"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///portfolio.db"
db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


# --- جداول قاعدة البيانات ---
class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(150))
    content = db.Column(db.Text)
    reply = db.Column(db.Text)


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150))
    email = db.Column(db.String(150), unique=True)
    password = db.Column(db.String(150))
    phone = db.Column(db.String(20))
    address = db.Column(db.String(200))
    bio = db.Column(db.Text)
    is_admin = db.Column(db.Boolean, default=False)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# تهيئة قاعدة البيانات وترقية حسابك للأدمن تلقائياً
with app.app_context():
    db.create_all()
    admin_candidate = User.query.filter_by(email="mahmoud33safwat@gmail.com").first()
    if admin_candidate:
        admin_candidate.is_admin = True
        db.session.commit()


# --- الصفحة الرئيسية (بحث + أقسام ديناميكية) ---
@app.route("/")
def home():
    all_books = [
        {
            "id": 1,
            "title": "ألف ليلة وليلة (السلسلة الكاملة)",
            "author": "التراث العربي",
            "image": "book1.jpg",
            "read_url": "/book/1",
            "desc": "موسوعة القصص العربية الخالدة، تضم حكايات شهرزاد للملك شهريار المليئة بالسحر.",
            "category": "featured",
        },
        {
            "id": 2,
            "title": "الخوف يطارد القرية",
            "author": "أجاثا كريستي",
            "image": "book3.jpg",
            "read_url": "#",
            "desc": "رواية غموض كلاسيكية حيث يسود الرعب قرية هادئة وتتوالى الأحداث في جو من التشويق.",
            "category": "recent",
        },
        {
            "id": 3,
            "title": "هيلين طروادة: إلياذة هوميروس",
            "author": "هوميروس",
            "image": "book4.jpg",
            "read_url": "#",
            "desc": "أعظم ملحمة في التاريخ، تروي قصة الحرب والحصار والأبطال في إلياذة هوميروس الخالدة.",
            "category": "most_read",
        },
        {
            "id": 4,
            "title": "الموت يزور بيمبرلي",
            "author": "بي. دي. جيمس",
            "image": "book2.jpg",
            "read_url": "#",
            "desc": "رواية مشوقة تأخذنا في رحلة غامضة إلى عالم بيمبرلي حيث تتقاطع الجريمة مع أحداث كبرياء وتحامل.",
            "category": "featured",
        },
    ]

    search_query = request.args.get("search", "").strip().lower()

    if search_query:
        filtered_books = [
            b
            for b in all_books
            if search_query in b["title"].lower() or search_query in b["author"].lower()
        ]
        return render_template(
            "index.html",
            search_active=True,
            search_results=filtered_books,
            search_query=search_query,
        )
    else:
        featured = [b for b in all_books if b["category"] == "featured"]
        recent = [b for b in all_books if b["category"] == "recent"]
        most_read = [b for b in all_books if b["category"] == "most_read"]
        return render_template(
            "index.html",
            search_active=False,
            featured=featured,
            recent=recent,
            most_read=most_read,
        )


# --- مسارات الحسابات (تسجيل، دخول، خروج) ---
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        hashed_pw = generate_password_hash(
            request.form.get("password"), method="pbkdf2:sha256"
        )
        new_user = User(
            name=request.form.get("name"),
            email=request.form.get("email"),
            phone=request.form.get("phone"),
            address=request.form.get("address"),
            bio=request.form.get("bio"),
            password=hashed_pw,
        )
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for("login"))
    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(email=request.form.get("email")).first()
        if user and check_password_hash(user.password, request.form.get("password")):
            login_user(user)
            return redirect(url_for("home"))
    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("home"))


# --- مسارات الرسائل والتواصل ---
@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        user_email = current_user.email if current_user.is_authenticated else "زائر"
        new_msg = Message(
            name=request.form.get("name"),
            email=user_email,
            content=request.form.get("message"),
        )
        db.session.add(new_msg)
        db.session.commit()
        return redirect(url_for("home"))
    return render_template("contact.html")


@app.route("/my-messages")
@login_required
def my_messages():
    user_messages = Message.query.filter_by(email=current_user.email).all()
    return render_template("messages.html", messages=user_messages)


# --- مسارات الأدمن ---
@app.route("/admin")
@login_required
def admin_panel():
    if not current_user.is_admin:
        return "غير مسموح", 403
    return render_template(
        "admin.html", messages=Message.query.all(), users=User.query.all()
    )


@app.route("/admin/reply/<int:msg_id>", methods=["POST"])
@login_required
def admin_reply(msg_id):
    if not current_user.is_admin:
        return "غير مسموح", 403
    message = Message.query.get(msg_id)
    if message:
        message.reply = request.form.get("reply_content")
        db.session.commit()
    return redirect(url_for("admin_panel"))


@app.route("/admin/promote/<int:user_id>")
@login_required
def promote_user(user_id):
    if not current_user.is_admin:
        return "غير مسموح", 403
    user = User.query.get(user_id)
    if user:
        user.is_admin = True
        db.session.commit()
    return redirect(url_for("admin_panel"))


@app.route("/admin/demote/<int:user_id>")
@login_required
def demote_user(user_id):
    if not current_user.is_admin:
        return "غير مسموح", 403
    if current_user.id == user_id:
        return "لا يمكنك إلغاء صلاحياتك بنفسك!", 400
    user = User.query.get(user_id)
    if user:
        user.is_admin = False
        db.session.commit()
    return redirect(url_for("admin_panel"))


# --- صفحة تفاصيل الكتاب (مع القارئ الداخلي) ---
@app.route("/book/<int:book_id>")
def book_details(book_id):
    if book_id == 1:
        book = {
            "title": "ألف ليلة وليلة (المجموعة الكاملة)",
            "author": "التراث العربي",
            "publisher": "مؤسسة هنداوي",
            "release_year": "2022",
            "format": "PDF",
            "image": "book1.jpg",
            "desc": "ألف ليلة وليلة هي مجموعة متنوعة من القصص الشعبية التي جُمعت في العصر الذهبي للإسلام، ترويها شهرزاد للملك شهريار في ليالٍ متتالية لإنقاذ حياتها.",
            "parts": [
                {"title": "الجزء الأول", "filename": "part1.pdf"},
                {"title": "الجزء الثاني", "filename": "part2.pdf"},
                {"title": "الجزء الثالث", "filename": "part3.pdf"},
                {"title": "الجزء الرابع", "filename": "part4.pdf"},
                {"title": "الجزء الخامس", "filename": "part5.pdf"},
                {"title": "الجزء السادس", "filename": "part6.pdf"},
            ],
        }
        return render_template("book_details.html", book=book)
    return "الكتاب غير موجود", 404


@app.route("/pdf/<filename>")
def serve_pdf(filename):
    return send_from_directory(
        "static/uploads", filename, mimetype="application/pdf", as_attachment=False
    )


if __name__ == "__main__":
    app.run(debug=True)
