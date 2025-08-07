from flask import Flask, render_template, redirect, url_for, request
from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Float
from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, SubmitField
from wtforms.validators import DataRequired, NumberRange
import requests


class EditReview(FlaskForm):
    rating = FloatField("Your Rating Out of 10 e.g. 7.5", validators=[DataRequired(), NumberRange(0.0, 10.0)])
    review = StringField("Your Review", validators=[DataRequired()])
    submit = SubmitField("Done")


class AddMovie(FlaskForm):
    title = StringField("Movie Title", validators=[DataRequired()])
    submit = SubmitField("Add Movie")


app = Flask(__name__)
app.config['SECRET_KEY'] = '8BYkEfBA6O6donzWlSihBXox7C0sKR6b'
Bootstrap5(app)

# CREATE DB
class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite+pysqlite:///movie-data.db"
db.init_app(app)


class Movie(db.Model):
    __tablename__ = "Movies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    description: Mapped[str] = mapped_column(String, nullable=False)
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    ranking: Mapped[int] = mapped_column(Integer, nullable=False)
    review: Mapped[str] = mapped_column(String, nullable=False)
    img_url: Mapped[str] = mapped_column(String, nullable=False)


with app.app_context():
    db.create_all()


@app.route("/")
def home():
    print(db.session.query(Movie).all())
    return render_template("index.html", movies=db.session.query(Movie).all())


@app.route("/edit", methods=["GET", "POST"])
def edit():
    id = request.args["id"]
    movie = db.session.query(Movie).where(Movie.id == id).first()
    editForm = EditReview()
    if editForm.validate_on_submit():
        db.session.query(Movie).where(Movie.id == id).update({
            "rating": editForm.rating.data,
            "review": editForm.review.data
        })
        db.session.commit()
        return redirect("/")
    return render_template("edit.html", title=movie.title, form=editForm)


@app.route("/delete")
def delete():
    db.session.query(Movie).where(Movie.id == request.args["id"]).delete()
    db.session.commit()
    return redirect("/")


@app.route("/add", methods=["GET", "POST"])
def add():
    addForm = AddMovie()
    if addForm.validate_on_submit():
        return redirect("/")
    return render_template("add.html", form=addForm)


if __name__ == '__main__':
    app.run(debug=True)