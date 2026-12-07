import os
import imghdr

from flask import Flask, render_template, redirect, url_for, flash, request, send_from_directory
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from sqlalchemy import inspect, text
from werkzeug.utils import secure_filename

from models import db, User, Student
from forms import ContactForm, LoginForm, RegistrationForm, StudentForm, ProfileForm

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev-secret-key-change-in-production"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///site.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = os.path.join(app.root_path, "static", "uploads")

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact", methods=["GET", "POST"])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        flash(f"Thank you, {form.name.data}! Your message has been received.")
        return redirect(url_for("contact"))
    return render_template("contact.html", form=form)


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("home"))

    form = RegistrationForm()

    if form.validate_on_submit():
        existing_user = User.query.filter(
            (User.username == form.username.data) |
            (User.email == form.email.data)
        ).first()

        if existing_user:
            flash("Username or email is already registered.")
            return render_template("register.html", form=form)

        user = User(
            username=form.username.data,
            email=form.email.data,
            role="viewer"
        )
        user.set_password(form.password.data)

        db.session.add(user)
        db.session.commit()

        flash("Registration successful! Please log in.")
        return redirect(url_for("login"))

    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("home"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash("Logged in successfully.")
            next_page = request.args.get("next")
            return redirect(next_page or url_for("dashboard"))
        flash("Invalid username or password.")
    return render_template("login.html", form=form)


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for("home"))


@app.route("/dashboard")
@login_required
def dashboard():
    analysis_folder = os.path.join(
        app.root_path, "analysis"
    )

    import pandas as pd

    statistics = pd.read_csv(
        os.path.join(analysis_folder, "descriptive_statistics.csv"),
        index_col=0
    )

    comparison = pd.read_csv(
        os.path.join(analysis_folder, "group_comparison.csv"),
        index_col=0
    )

    return render_template(
        "dashboard.html",
        statistics=statistics,
        comparison=comparison
    )

@app.route("/students", methods=["GET", "POST"])
@login_required
def students():
    form = StudentForm()

    if request.method == "POST":
        if current_user.role != "admin":
            flash("You do not have permission to add students.")
            return redirect(url_for("students"))

        if form.validate_on_submit():
            student = Student(
                name=form.name.data,
                course=form.course.data
            )
            db.session.add(student)
            db.session.commit()
            flash("Student added successfully.")
            return redirect(url_for("students"))

    all_students = Student.query.order_by(Student.name.asc()).all()

    return render_template(
        "students.html",
        form=form,
        students=all_students
    )


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    form = ProfileForm()

    if form.validate_on_submit():
        current_user.display_name = form.display_name.data

        image_file = form.image.data

        if image_file and image_file.filename:
            filename = secure_filename(image_file.filename)
            extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

            allowed_extensions = {"jpg", "jpeg", "png"}
            allowed_mimes = {"image/jpeg", "image/png"}

            detected = imghdr.what(image_file.stream)
            image_file.stream.seek(0)

            if (
                extension not in allowed_extensions
                or image_file.mimetype not in allowed_mimes
                or detected not in {"jpeg", "png"}
            ):
                flash("Please upload a valid JPG or PNG image.")
                return redirect(url_for("profile"))

            image_filename = f"user_{current_user.id}_{filename}"
            image_path = os.path.join(
                app.config["UPLOAD_FOLDER"],
                image_filename
            )

            image_file.save(image_path)
            current_user.image_filename = image_filename

        db.session.commit()
        flash("Profile updated successfully!")
        return redirect(url_for("profile"))

    if request.method == "GET":
        form.display_name.data = (
            current_user.display_name or current_user.username
        )

    return render_template(
        "profile.html",
        form=form,
        user=current_user
    )


@app.route("/analysis-files/<path:filename>")
@login_required
def analysis_files(filename):
    analysis_folder = os.path.join(
        app.root_path, "analysis"
    )

    return send_from_directory(
        analysis_folder,
        filename
    )

@app.route("/students/delete/<int:student_id>", methods=["POST"])
@login_required
def delete_student(student_id):
    if current_user.role != "admin":
        flash("You do not have permission to delete students.")
        return redirect(url_for("students"))

    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()

    flash("Student deleted successfully.")
    return redirect(url_for("students"))

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        columns = [
            column["name"]
            for column in inspect(db.engine).get_columns("user")
        ]

        with db.engine.begin() as connection:
            if "role" not in columns:
                connection.execute(
                    text("ALTER TABLE user ADD COLUMN role VARCHAR(20) NOT NULL DEFAULT 'viewer'")
                )

            if "display_name" not in columns:
                connection.execute(
                    text("ALTER TABLE user ADD COLUMN display_name VARCHAR(100)")
                )

            if "image_filename" not in columns:
                connection.execute(
                    text("ALTER TABLE user ADD COLUMN image_filename VARCHAR(255)")
                )

    app.run(debug=True)