from flask import Blueprint, redirect, url_for, render_template, flash, jsonify, request
from flask_login import current_user, login_user, login_required, logout_user
from models import User, Device
from forms import UserLoginForm, UserRegisterForm, DeviceForm
from extensions import db
import datetime
from api import TVController
import json

app_blueprint = Blueprint('app_blueprint', __name__, url_prefix='/smart-home', 
                         static_folder='static', template_folder='templates')

@app_blueprint.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('app_blueprint.dashboard'))  
    return redirect(url_for('app_blueprint.login'))  

@app_blueprint.route('/register', methods=['GET', 'POST'])
def register():
    form = UserRegisterForm()
    if form.validate_on_submit():
        username = form.username.data
        email = form.email.data
        password = form.password.data
        
        try:
            user = User(username=username, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('app_blueprint.login'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred during registration. Please try again.', 'error')
    
    return render_template('register.html', form=form)

@app_blueprint.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('app_blueprint.dashboard'))
    
    form = UserLoginForm()
    if form.validate_on_submit():
        email = form.email.data
        password = form.password.data
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password): 
            login_user(user)
            
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('app_blueprint.dashboard'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('login.html', form=form)

@app_blueprint.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('app_blueprint.login'))

@app_blueprint.route('/dashboard')
@login_required
def dashboard():
    devices = Device.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', devices=devices)


@app_blueprint.route('/add_device', methods=['GET', 'POST'])
@login_required
def add_device():
    form = DeviceForm()
    if form.validate_on_submit():
        device = Device(
            name=form.name.data,
            device_type=form.device_type.data ,
            ip_address=form.ip_address.data,
            mac_address=form.mac_address.data,
            port=form.port.data | 8080,
            api_key=form.api_key.data,
            user_id=current_user.id
        )
        db.session.add(device)
        db.session.commit()
        
        flash('Device added successfully!', 'success')
        return redirect(url_for('app_blueprint.dashboard'))
    
    return render_template('add_device.html', form = form)

@app_blueprint.route('/device/<int:device_id>/control', methods=['POST'])
@login_required
def control_device(device_id):
    device = Device.query.filter_by(id=device_id, user_id=current_user.id).first_or_404()
    command = request.json.get('command')
    
    controller = TVController()
    success = False
    
    if device.device_type == 'samsung':
        success = controller.samsung_control(device.ip_address, device.port, command, device.api_key)
    elif device.device_type == 'lg':
        success = controller.lg_control(device.ip_address, device.port, command, device.api_key)
    elif device.device_type == 'sony':
        success = controller.sony_control(device.ip_address, device.port, command, device.api_key)
    elif device.device_type == 'hisense':
        success = controller.hisense_control(device.ip_address, device.port, command, device.api_key)
    
    if success:
        device.last_activity = datetime.utcnow()
        db.session.commit()
    
    return jsonify({'success': success, 'message': 'Command sent' if success else 'Command failed'})

@app_blueprint.route('/device/<int:device_id>/delete', methods=['POST'])
@login_required
def delete_device(device_id):
    device = Device.query.filter_by(id=device_id, user_id=current_user.id).first_or_404()
    db.session.delete(device)
    db.session.commit()
    
    flash('Device deleted successfully!', 'success')
    return redirect(url_for('app_blueprint.dashboard'))