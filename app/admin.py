from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from .models import TravelPackage, User, Transaction
from .forms import TravelPackageForm, UserForm
from . import db

bp = Blueprint('admin', __name__, url_prefix='/admin')

@bp.before_request
@login_required
def require_admin():
    if current_user.role != 'admin':
        flash('Acesso restrito a administradores.', 'danger')
        return redirect(url_for('main.dashboard'))

@bp.route('/')
def admin_dashboard():
    total_users = User.query.count()
    total_transactions = Transaction.query.count()
    recent_transactions = Transaction.query.order_by(
        Transaction.created_at.desc()
    ).limit(10).all()
    
    return render_template('admin/dashboard.html',
                         total_users=total_users,
                         total_transactions=total_transactions,
                         recent_transactions=recent_transactions)

@bp.route('/packages')
def manage_packages():
    packages = TravelPackage.query.all()
    return render_template('packages/list.html', packages=packages, admin=True)

@bp.route('/package/create', methods=['GET', 'POST'])
def create_package():
    form = TravelPackageForm()
    
    if form.validate_on_submit():
        package = TravelPackage(
            destination=form.destination.data,
            description=form.description.data,
            start_date=form.start_date.data,
            end_date=form.end_date.data,
            price=form.price.data,
            category=form.category.data,
            max_capacity=form.max_capacity.data,
            min_capacity=form.min_capacity.data,
            is_active=form.is_active.data
        )
        
        db.session.add(package)
        
      
        transaction = Transaction(
            action='create_package',
            details=f'Pacote criado: {form.destination.data}',
            user_id=current_user.id,
            package_id=package.id
        )
        db.session.add(transaction)
        
        db.session.commit()
        flash('Pacote criado com sucesso!', 'success')
        return redirect(url_for('admin.manage_packages'))
    
    return render_template('packages/create.html', form=form)

@bp.route('/package/<int:package_id>/edit', methods=['GET', 'POST'])
def edit_package(package_id):
    package = TravelPackage.query.get_or_404(package_id)
    form = TravelPackageForm(obj=package)
    
    if form.validate_on_submit():
        form.populate_obj(package)
        
     
        transaction = Transaction(
            action='update_package',
            details=f'Pacote atualizado: {form.destination.data}',
            user_id=current_user.id,
            package_id=package.id
        )
        db.session.add(transaction)
        
        db.session.commit()
        flash('Pacote atualizado com sucesso!', 'success')
        return redirect(url_for('admin.manage_packages'))
    
    return render_template('packages/edit.html', form=form, package=package)

@bp.route('/users')
def manage_users():
    users = User.query.all()
    return render_template('admin/users.html', users=users)

@bp.route('/user/create', methods=['GET', 'POST'])
def create_user():
    form = UserForm()
    
    if form.validate_on_submit():
        user = User(
            name=form.name.data,
            email=form.email.data,
            role=form.role.data
        )
        user.set_password(form.password.data)
        
        db.session.add(user)
        
        
        transaction = Transaction(
            action='create_user',
            details=f'Usuário criado: {form.email.data}',
            user_id=current_user.id
        )
        db.session.add(transaction)
        
        db.session.commit()
        flash('Usuário criado com sucesso!', 'success')
        return redirect(url_for('admin.manage_users'))
    
    return render_template('admin/user_form.html', form=form)