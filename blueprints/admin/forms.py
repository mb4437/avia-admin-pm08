from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    SelectField,
    DecimalField,
    IntegerField,
    BooleanField,
)
from wtforms.validators import DataRequired, Length, NumberRange


class LoginForm(FlaskForm):
    login = StringField("Логин", validators=[DataRequired(), Length(min=3, max=50)])
    password = PasswordField("Пароль", validators=[DataRequired(), Length(min=3, max=128)])
    remember = BooleanField("Запомнить меня на этом устройстве")


class AirlineForm(FlaskForm):
    iata_code = StringField("Код IATA", validators=[DataRequired(), Length(min=2, max=2)])
    name = StringField("Название авиакомпании", validators=[DataRequired(), Length(min=2, max=120)])
    country = StringField("Страна", validators=[DataRequired(), Length(min=2, max=80)])
    is_active = BooleanField("Активна", default=True)


class FlightForm(FlaskForm):
    flight_number = StringField("Номер рейса", validators=[DataRequired(), Length(min=3, max=16)])
    airline_id = SelectField("Авиакомпания", coerce=int, validators=[DataRequired()])
    origin_iata = StringField("Аэропорт вылета (IATA)", validators=[DataRequired(), Length(min=3, max=3)])
    dest_iata = StringField("Аэропорт прилёта (IATA)", validators=[DataRequired(), Length(min=3, max=3)])
    total_seats = IntegerField("Мест на борту", validators=[DataRequired(), NumberRange(min=10, max=600)])
    status = SelectField(
        "Статус",
        choices=[
            ("scheduled", "Активен"),
            ("delayed", "Задержан"),
            ("cancelled", "Отменён"),
        ],
    )


class TariffForm(FlaskForm):
    flight_id = SelectField("Рейс", coerce=int, validators=[DataRequired()])
    cabin_class = SelectField("Класс обслуживания", choices=[("Economy", "Эконом"), ("Business", "Бизнес")])
    price = DecimalField("Стоимость (₽)", places=2, validators=[DataRequired(), NumberRange(min=500)])
    baggage_kg = IntegerField("Багаж (кг)", validators=[NumberRange(min=0, max=50)], default=23)
    is_refundable = BooleanField("Возвратный тариф")
