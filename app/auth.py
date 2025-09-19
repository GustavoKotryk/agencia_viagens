from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user
from .models import User, Transaction
from .forms import LoginForm
from . import db

bp = Blueprint('auth', __name__, url_prefix='/auth')

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            
           
            transaction = Transaction(
                action='login',
                details=f'Usuário {user.email} fez login',
                user_id=user.id
            )
            db.session.add(transaction)
            db.session.commit()
            
            flash('Login realizado com sucesso!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('main.dashboard'))
        else:
            flash('Email ou senha incorretos', 'danger')
    
    return render_template('login.html', form=form)

@bp.route('/logout')
def logout():

    transaction = Transaction(
        action='logout',
        details=f'Usuário {current_user.email} fez logout',
        user_id=current_user.id
    )
    db.session.add(transaction)
    db.session.commit()
    
    logout_user()
    flash('Você foi desconectado.', 'info')
    return redirect(url_for('auth.login'))