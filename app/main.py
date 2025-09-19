from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from .models import TravelPackage, Reservation, Transaction
from .forms import ReservationForm
from . import db
from datetime import datetime

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    packages = TravelPackage.query.filter_by(is_active=True).all()
    return render_template('index.html', packages=packages)

@bp.route('/dashboard')
@login_required
def dashboard():
    total_packages = TravelPackage.query.count()
    total_reservations = Reservation.query.count()
    pending_reservations = Reservation.query.filter_by(status='pending').count()
    
    recent_reservations = Reservation.query.order_by(
        Reservation.created_at.desc()
    ).limit(5).all()
    
    return render_template('dashboard.html',
                         total_packages=total_packages,
                         total_reservations=total_reservations,
                         pending_reservations=pending_reservations,
                         recent_reservations=recent_reservations)

@bp.route('/packages')
@login_required
def packages():
    packages_list = TravelPackage.query.all()
    return render_template('packages/list.html', packages=packages_list)

@bp.route('/reservations')
@login_required
def reservations():
    reservations_list = Reservation.query.all()
    return render_template('reservations/list.html', reservations=reservations_list)

@bp.route('/reservation/create/<int:package_id>', methods=['GET', 'POST'])
@login_required
def create_reservation(package_id):
    package = TravelPackage.query.get_or_404(package_id)
    form = ReservationForm()
    
    if form.validate_on_submit():
   
        if package.current_bookings + form.num_people.data > package.max_capacity:
            flash('Não há vagas suficientes para este pacote.', 'danger')
            return render_template('reservations/create.html', form=form, package=package)
        
        reservation = Reservation(
            customer_name=form.customer_name.data,
            customer_email=form.customer_email.data,
            customer_phone=form.customer_phone.data,
            num_people=form.num_people.data,
            special_requests=form.special_requests.data,
            package_id=package_id,
            agent_id=current_user.id,
            status='confirmed'
        )
        
        
        package.current_bookings += form.num_people.data
        
        # Check if minimum capacity is reached
        if package.current_bookings >= package.min_capacity:
            flash('Capacidade mínima atingida para este pacote!', 'success')
        
        db.session.add(reservation)
        
       
        transaction = Transaction(
            action='create_reservation',
            details=f'Reserva criada para {form.customer_name.data} no pacote {package.destination}',
            user_id=current_user.id,
            reservation_id=reservation.id,
            package_id=package_id
        )
        db.session.add(transaction)
        
        db.session.commit()
        flash('Reserva criada com sucesso!', 'success')
        return redirect(url_for('main.reservations'))
    
    return render_template('reservations/create.html', form=form, package=package)

@bp.route('/reservation/<int:reservation_id>/cancel')
@login_required
def cancel_reservation(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    package = reservation.package
    
    if reservation.status == 'cancelled':
        flash('Esta reserva já foi cancelada.', 'warning')
        return redirect(url_for('main.reservations'))
    
    reservation.status = 'cancelled'
    package.current_bookings -= reservation.num_people
    
   
    transaction = Transaction(
        action='cancel_reservation',
        details=f'Reserva cancelada para {reservation.customer_name}',
        user_id=current_user.id,
        reservation_id=reservation.id,
        package_id=package.id
    )
    db.session.add(transaction)
    
    db.session.commit()
    flash('Reserva cancelada com sucesso.', 'success')
    return redirect(url_for('main.reservations'))

@bp.route('/reservation/<int:reservation_id>/checkin')
@login_required
def checkin_reservation(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    
    if reservation.status != 'confirmed':
        flash('Apenas reservas confirmadas podem fazer check-in.', 'warning')
        return redirect(url_for('main.reservations'))
    
    reservation.status = 'completed'
    
    transaction = Transaction(
        action='checkin_reservation',
        details=f'Check-in realizado para {reservation.customer_name}',
        user_id=current_user.id,
        reservation_id=reservation.id,
        package_id=reservation.package.id
    )
    db.session.add(transaction)
    
    db.session.commit()
    flash('Check-in realizado com sucesso.', 'success')
    return redirect(url_for('main.reservations'))