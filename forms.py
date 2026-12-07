from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SubmitField, FileField
from wtforms.validators import DataRequired, Email, EqualTo, Length
from flask_wtf.file import FileAllowed


class ContactForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    message = TextAreaField("Message", validators=[DataRequired(), Length(min=5, max=1000)])
    submit = SubmitField("Send Message")


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Login")


class RegistrationForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField(
    "Email",
    description="Your school email address",
    validators=[DataRequired(), Email(), Length(max=50)]
)
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")],
    )
    submit = SubmitField("Register")


class StudentForm(FlaskForm):
    name = StringField("Student Name", validators=[DataRequired(), Length(min=2, max=120)])
    course = StringField("Course", validators=[DataRequired(), Length(min=2, max=120)])
    submit = SubmitField("Add Student")

class ProfileForm(FlaskForm):
    display_name = StringField(
        "Display Name",
        validators=[DataRequired(), Length(max=100)]
    )
    image = FileField(
        "Profile Picture",
        validators=[FileAllowed(["jpg", "jpeg", "png"], "Images only!")]
    )
    submit = SubmitField("Update Profile")