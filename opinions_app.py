from datetime import datetime, timezone
import os

from flask import Flask, flash, redirect, render_template, url_for
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional, URL
from sqlalchemy import func

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///db.sqlite3')
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'local-development-key')
db = SQLAlchemy(app)
migrate = Migrate(app, db)


def current_time():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Opinion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(128), nullable=False)
    text = db.Column(db.Text, unique=True, nullable=False)
    source = db.Column(db.String(256))
    timestamp = db.Column(db.DateTime, index=True, default=current_time, nullable=False)


class OpinionForm(FlaskForm):
    title = StringField('Название фильма', validators=[DataRequired(), Length(max=128)])
    text = TextAreaField('Мнение', validators=[DataRequired()])
    source = StringField('Ссылка на обзор', validators=[Optional(), Length(max=256), URL()])


@app.route('/')
def index_view():
    opinion = db.session.execute(
        db.select(Opinion).order_by(func.random()).limit(1)
    ).scalar_one_or_none()
    return render_template('index.html', opinion=opinion)


@app.route('/opinion/<int:opinion_id>')
def opinion_view(opinion_id):
    opinion = db.get_or_404(Opinion, opinion_id)
    return render_template('opinion.html', opinion=opinion)


@app.route('/create/', methods=['GET', 'POST'])
def create_view():
    form = OpinionForm()
    if form.validate_on_submit():
        existing = db.session.execute(
            db.select(Opinion).where(Opinion.text == form.text.data)
        ).scalar_one_or_none()
        if existing:
            form.text.errors.append('Такое мнение уже существует.')
        else:
            opinion = Opinion(
                title=form.title.data, text=form.text.data, source=form.source.data
            )
            db.session.add(opinion)
            db.session.commit()
            flash('Мнение опубликовано.')
            return redirect(url_for('opinion_view', opinion_id=opinion.id))
    return render_template('create.html', form=form)


@app.errorhandler(404)
def page_not_found(error):
    return render_template('404.html'), 404


if __name__ == '__main__':
    app.run()
