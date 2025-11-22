from flask import Blueprint, render_template

content = Blueprint('content', __name__)


@content.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')


@content.route('/study-journey')
def study_journey():
    return render_template('study_journey.html')


@content.route('/reflections')
def reflections():
    return render_template('reflections.html')


@content.route('/achievements')
def achievements():
    return render_template('achievements.html')


@content.route('/new-note')
def new_note():
    return render_template('new_note.html')


@content.route('/bookmarks')
def bookmarks():
    return render_template('bookmarks.html')


@content.route('/weekly-review')
def weekly_review():
    return render_template('weekly_review.html')
