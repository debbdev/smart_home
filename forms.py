from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, IntegerField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError, IPAddress, Optional
from models import User, Device

class UserRegisterForm(FlaskForm):
    username = StringField('Username', 
                          validators=[
                              DataRequired(), 
                              Length(min=3, max=80, message='Username must be between 3 and 80 characters')
                          ])
    email = StringField('Email', 
                       validators=[
                           DataRequired(), 
                           Email(message='Invalid email address'),
                           Length(max=120)
                       ])
    password = PasswordField('Password', 
                            validators=[
                                DataRequired(), 
                                Length(min=8, message='Password must be at least 8 characters long')
                            ])
    confirm_password = PasswordField('Confirm Password', 
                                    validators=[
                                        DataRequired(), 
                                        EqualTo('password', message='Passwords must match')
                                    ])
    submit = SubmitField('Register')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already exists. Please choose a different one.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Please use a different one.')


class UserLoginForm(FlaskForm):
    email = StringField('Email', 
                       validators=[
                           DataRequired(), 
                           Email(message='Invalid email address')
                       ])
    password = PasswordField('Password', 
                            validators=[DataRequired()])
    submit = SubmitField('Login')


class DeviceForm(FlaskForm):
    name = StringField('Device Name', 
                      validators=[
                          DataRequired(), 
                          Length(min=1, max=100, message='Device name must be between 1 and 100 characters')
                      ])
    device_type = SelectField('TV Brand', 
                             choices=[
                                 ('samsung', 'Samsung TV'),
                                 ('hisense', 'Hisense TV'),
                                 ('sony', 'Sony TV'),
                                 ('lg', 'LG TV')
                             ],
                             validators=[DataRequired()])
    ip_address = StringField('IP Address', 
                            validators=[
                                DataRequired(), 
                                IPAddress(message='Invalid IP address format')
                            ])
    mac_address = StringField('MAC Address', 
                             validators=[
                                 Optional(),
                                 Length(max=17, message='MAC address must be in format XX:XX:XX:XX:XX:XX')
                             ])
    port = IntegerField('Port', 
                       validators=[Optional()],
                       default=8080)
    api_key = StringField('API Key', 
                         validators=[
                             Optional(), 
                             Length(max=200)
                         ])
    submit = SubmitField('Save Device')

    def validate_mac_address(self, mac_address):
        if mac_address.data:
            import re
            mac_pattern = re.compile(r'^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$')
            if not mac_pattern.match(mac_address.data):
                raise ValidationError('MAC address must be in format XX:XX:XX:XX:XX:XX')

    def validate_port(self, port):
        if port.data and (port.data < 1 or port.data > 65535):
            raise ValidationError('Port must be between 1 and 65535')
        
    def validate_ip_address(self, ip_address):
        device_ip = Device.query.filter_by(ip_address=ip_address.data).first()
        if device_ip and device_ip.id != getattr(self, 'device_id', None):
            raise ValidationError('IP Address already exists. Please choose a different one.')