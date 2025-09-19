from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField, DateField, IntegerField, FloatField, SelectField, BooleanField
from wtforms.validators import DataRequired, Email, Length, NumberRange, ValidationError
from .models import User

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Senha', validators=[DataRequired()])
    submit = SubmitField('Entrar')

class TravelPackageForm(FlaskForm):
    destination = StringField('Destino', validators=[DataRequired(), Length(max=200)])
    description = TextAreaField('Descrição')
    start_date = DateField('Data de Início', format='%Y-%m-%d', validators=[DataRequired()])
    end_date = DateField('Data de Término', format='%Y-%m-%d', validators=[DataRequired()])
    price = FloatField('Preço', validators=[DataRequired(), NumberRange(min=0)])
    category = SelectField('Categoria', choices=[
        ('beach', 'Praia'),
        ('mountain', 'Montanha'),
        ('city', 'Cidade'),
        ('adventure', 'Aventura'),
        ('cultural', 'Cultural')
    ], validators=[DataRequired()])
    max_capacity = IntegerField('Capacidade Máxima', validators=[DataRequired(), NumberRange(min=1)])
    min_capacity = IntegerField('Capacidade Mínima', validators=[DataRequired(), NumberRange(min=1)])
    is_active = BooleanField('Pacote Ativo')
    submit = SubmitField('Salvar')

class ReservationForm(FlaskForm):
    customer_name = StringField('Nome do Cliente', validators=[DataRequired(), Length(max=100)])
    customer_email = StringField('Email do Cliente', validators=[DataRequired(), Email()])
    customer_phone = StringField('Telefone do Cliente', validators=[DataRequired()])
    num_people = IntegerField('Número de Pessoas', validators=[DataRequired(), NumberRange(min=1)])
    special_requests = TextAreaField('Pedidos Especiais')
    submit = SubmitField('Criar Reserva')

class UserForm(FlaskForm):
    name = StringField('Nome', validators=[DataRequired(), Length(max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Senha', validators=[DataRequired(), Length(min=6)])
    role = SelectField('Perfil', choices=[
        ('agent', 'Agente'),
        ('admin', 'Administrador')
    ], validators=[DataRequired()])
    submit = SubmitField('Salvar')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email já está em uso.')