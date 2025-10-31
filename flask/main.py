from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from flask import request, redirect, url_for

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

app = Flask(__name__) # creating flask app
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db' # connecting flask app to sqllite database
db.init_app(app)

class User(db.Model):
    id: Mapped[int] = mapped_column(primary_key = True) # basically creating a mapping between a User's id and the id column in sqllite, primary key
    username: Mapped[str] = mapped_column(String(50), unique = True)
    email: Mapped[str]

with app.app_context():
    db.create_all()

@app.route("/users")
def get_user_list():
    users = db.session.execute(db.select(User)).scalars()
    return render_template("user/list.html", users=users)

@app.route("/users/create", methods=["GET", "POST"])
def user_create():
    if request.method == "POST":
        user = User(
            username=request.form["username"],
            email=request.form["email"],
        )
        db.session.add(user)
        db.session.commit()
        return redirect(url_for("get_user_detail", id=user.id))

    return render_template("user/create.html")

@app.route("/user/<int:id>")
def get_user_detail(id):
    user = db.get_or_404(User, id)
    return render_template("user/detail.html", user=user)

@app.route("/user/<int:id>/delete", methods=["GET", "POST"])
def delete_user(id):
    user = db.get_or_404(User, id)

    if request.method == "POST":
        db.session.delete(user)
        db.session.commit()
        return redirect(url_for("get_user_list"))

    return render_template("user/delete.html", user=user)

@app.route("/")
def home():
    return redirect(url_for("get_user_list"))
    
if __name__ == '__main__':
    app.run(debug=True)