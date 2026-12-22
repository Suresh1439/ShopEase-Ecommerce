import re
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User
auth = Blueprint('auth', __name__)
@auth.route('/register', methods=['GET','POST'])
def register():
    if current_user.is_authenticated: return redirect(url_for('index'))
    if request.method == 'POST':
        name=request.form.get('name','').strip(); email=request.form.get('email','').strip().lower(); password=request.form.get('password','')
        if len(name)<2 or len(name)>100: flash('Please enter your name (2–100 characters).','error')
        elif not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email): flash('Enter a valid email address.','error')
        elif len(password)<8: flash('Password must be at least 8 characters.','error')
        elif User.query.filter_by(email=email).first(): flash('An account already exists for that email.','error')
        else:
            user=User(name=name,email=email); user.set_password(password); db.session.add(user); db.session.commit(); login_user(user); flash('Welcome to ShopEase.','success'); return redirect(url_for('index'))
    return render_template('register.html')
@auth.route('/login', methods=['GET','POST'])
def login():
    if current_user.is_authenticated: return redirect(url_for('index'))
    if request.method=='POST':
        user=User.query.filter_by(email=request.form.get('email','').strip().lower()).first()
        if user and user.check_password(request.form.get('password','')):
            login_user(user, remember=request.form.get('remember')=='yes'); flash('You’re signed in.','success')
            target=request.args.get('next','')
            return redirect(target if target.startswith('/') and not target.startswith('//') else url_for('index'))
        flash('Email or password was not recognised.','error')
    return render_template('login.html')
@auth.post('/logout')
@login_required
def logout(): logout_user(); flash('You have been signed out.','success'); return redirect(url_for('index'))
