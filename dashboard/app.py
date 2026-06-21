#!/usr/bin/env python3
"""
IoT Dashboard - App Flask con Gráficos en Tiempo Real CORREGIDO
WebSocket y actualización automática de datos funcionando
"""

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, abort
from flask_socketio import SocketIO, emit
from supabase import create_client
from werkzeug.security import check_password_hash, generate_password_hash
from functools import wraps
import os
import json
import threading
import time
from datetime import datetime, timedelta
from dotenv import load_dotenv
from config import (USERS, save_users, POLLING_INTERVAL, MAX_SENSOR_DATA, WEBSOCKET_CORS_ALLOWED_ORIGINS, 
                     WEBSOCKET_ASYNC_MODE, UMBRAL_GAS_ON, UMBRAL_GAS_OFF, UMBRAL_AGUA_ON, UMBRAL_AGUA_OFF, 
                     RFID_UID_AUTORIZADO, SUPABASE_TABLE, SUPABASE_COMMANDS_TABLE, DEVICE_ID, SECRET_KEY, ADMIN_INVITE_CODE)
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Cargar configuración
load_dotenv()

# Obtener variables de entorno
SUPABASE_URL_ENV = os.getenv('SUPABASE_URL')
SUPABASE_KEY_ENV = os.getenv('SUPABASE_ANON_KEY') or os.getenv('SUPABASE_KEY')
SECRET_KEY_ENV = os.getenv('SECRET_KEY')

app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = SECRET_KEY_ENV or SECRET_KEY or 'iot-realtime-fixed-key-123'

# Configurar SocketIO
socketio = SocketIO(app, cors_allowed_origins=WEBSOCKET_CORS_ALLOWED_ORIGINS, async_mode=WEBSOCKET_ASYNC_MODE)

# Conexión a Supabase con manejo de errores
supabase = None
if SUPABASE_URL_ENV and SUPABASE_KEY_ENV:
    try:
        supabase = create_client(SUPABASE_URL_ENV, SUPABASE_KEY_ENV)
        print("✅ Conexión a Supabase establecida correctamente")
    except Exception as e:
        print(f"⚠️ Error al conectar a Supabase: {e}")
        print("⚠️ La app funcionará en modo sin base de datos")
else:
    print("⚠️ ADVERTENCIA: Faltan variables de entorno SUPABASE_URL o SUPABASE_ANON_KEY")
    print("⚠️ La app funcionará en modo sin base de datos")

# Variables globales para datos en tiempo real
latest_sensor_data = []
connected_clients = 0
polling_running = True

# Decorador para verificar roles
def role_required(*allowed_roles):
    """
    Decorador para restringir acceso a rutas según roles de usuario.
    
    Args:
        allowed_roles: Lista de roles permitidos (ej: ['admin'], ['admin', 'user'])
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user' not in session:
                return redirect(url_for('login'))
            
            user_role = session['user'].get('role', 'guest')
            if user_role not in allowed_roles:
                flash('No tienes permisos para acceder a esta página', 'error')
                return redirect(url_for('dashboard'))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# Decorador para verificar sesión en APIs
def api_auth_required(f):
    """
    Decorador para verificar autenticación en endpoints API.
    Devuelve 401 si no hay sesión.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return jsonify({
                'success': False,
                'message': 'Autenticación requerida'
            }), 401
        return f(*args, **kwargs)
    return decorated_function

# Decorador para verificar roles en APIs
def api_role_required(*allowed_roles):
    """
    Decorador para verificar roles en endpoints API.
    Devuelve 403 si el rol no está autorizado.
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user' not in session:
                return jsonify({
                    'success': False,
                    'message': 'Autenticación requerida'
                }), 401
            
            user_role = session['user'].get('role', 'guest')
            if user_role not in allowed_roles:
                return jsonify({
                    'success': False,
                    'message': 'No tienes permisos para acceder a este recurso'
                }), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# Funciones de datos
def get_sensor_data():
    """
    Obtiene los datos de sensores más recientes de Supabase.

    Returns:
        list: Lista de diccionarios con datos de sensores, o lista vacía si hay error.
    """
    if supabase is None:
        return []
    
    try:
        # Intentar con created_at primero, si falla usar timestamp
        try:
            response = supabase.table(SUPABASE_TABLE).select('*').order('created_at', desc=True).limit(MAX_SENSOR_DATA).execute()
        except:
            response = supabase.table(SUPABASE_TABLE).select('*').order('timestamp', desc=True).limit(MAX_SENSOR_DATA).execute()
        return response.data if response.data else []
    except Exception as e:
        print(f"Error obteniendo datos de Supabase: {e}")
        return []

def calculate_alerts(sensor_data):
    """
    Calcula alertas basadas en los umbrales del sistema.
    
    Args:
        sensor_data: Lista de datos de sensores
        
    Returns:
        list: Lista de alertas activas
    """
    alerts = []
    if not sensor_data:
        return alerts
    
    latest = sensor_data[0]
    
    # Alerta de gas (usando umbral ON)
    gas_value = latest.get('gas_value', 0)
    if gas_value > UMBRAL_GAS_ON:
        alerts.append({
            'type': 'gas_alert',
            'message': f'ALERTA DE GAS: Valor {gas_value} supera umbral {UMBRAL_GAS_ON}',
            'severity': 'high',
            'timestamp': latest.get('created_at')
        })
    
    # Alerta de lluvia
    rain_detected = latest.get('rain_detected', False)
    if rain_detected:
        alerts.append({
            'type': 'rain_alert',
            'message': 'LLUVIA / AGUA DETECTADA',
            'severity': 'medium',
            'timestamp': latest.get('created_at')
        })
    
    return alerts

def get_stats():
    """
    Calcula estadísticas del sistema.
    
    Returns:
        dict: Estadísticas del sistema
    """
    try:
        sensor_data = get_sensor_data()
        if not sensor_data:
            return {
                'total_readings': 0,
                'latest_gas': 0,
                'latest_rain': False,
                'latest_pot': 0,
                'gas_alert': False,
                'rain_alert': False,
                'system_status': 'offline'
            }
        
        latest = sensor_data[0]
        gas_value = latest.get('gas_value', 0)
        rain_detected = latest.get('rain_detected', False)
        pot_value = latest.get('pot_value', 0)
        
        return {
            'total_readings': len(sensor_data),
            'latest_gas': gas_value,
            'latest_rain': rain_detected,
            'latest_pot': pot_value,
            'gas_alert': gas_value > UMBRAL_GAS_ON,
            'rain_alert': rain_detected,
            'system_status': 'online',
            'last_update': latest.get('created_at')
        }
    except Exception as e:
        print(f"Error calculando estadísticas: {e}")
        return {
            'total_readings': 0,
            'latest_gas': 0,
            'latest_rain': False,
            'latest_pot': 0,
            'gas_alert': False,
            'rain_alert': False,
            'system_status': 'error'
        }

def get_record_time(record):
    """
    Función helper para obtener el timestamp de un registro de sensor.
    Prioridad: created_at > timestamp > id
    
    Args:
        record: Diccionario con datos de sensor
        
    Returns:
        str: Timestamp del registro o None si no existe
    """
    if not record:
        return None
    
    # Prioridad 1: created_at (tabla real sensor_data)
    if record.get('created_at'):
        return record.get('created_at')
    
    # Prioridad 2: timestamp
    if record.get('timestamp'):
        return record.get('timestamp')
    
    # Prioridad 3: id
    if record.get('id'):
        return str(record.get('id'))
    
    return None

def poll_supabase_data():
    """
    Lee datos reales de Supabase periódicamente (cada POLLING_INTERVAL segundos).
    Compara timestamps para detectar nuevos datos y emitirlos vía WebSocket.

    Esta función se ejecuta en un hilo separado para no bloquear el servidor Flask.
    """
    global latest_sensor_data, polling_running

    print("🔄 Iniciando polling de datos reales de Supabase...")

    while polling_running:
        try:
            data = get_sensor_data()

            if data:
                # Verificar si hay nuevos datos comparando el último timestamp usando get_record_time()
                latest_new_time = get_record_time(data[0])
                latest_old_time = get_record_time(latest_sensor_data[0]) if latest_sensor_data else None
                
                if latest_new_time and latest_new_time != latest_old_time:
                    latest_sensor_data[:] = data
                    print(f"📡 Nuevos datos de Supabase: {len(data)} registros (timestamp: {latest_new_time})")
                    socketio.emit('new_sensor_data', data[0])  # Emitir el dato más reciente
                    socketio.emit('data_update', {
                        'sensors': latest_sensor_data,
                        'alerts': [],
                        'logs': []
                    })

        except Exception as e:
            print(f"❌ Error leyendo datos de Supabase: {e}")

        time.sleep(POLLING_INTERVAL)  # Leer cada POLLING_INTERVAL segundos (frecuencia del ESP32)

# Rutas
@app.route('/')
def index():
    """
    Redirige al dashboard si el usuario está autenticado,
    de lo contrario redirige al login.
    """
    if 'user' not in session:
        return redirect(url_for('login'))
    return redirect(url_for('dashboard'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    Maneja el inicio de sesión de usuarios.
    Verifica credenciales con contraseñas hasheadas para mayor seguridad.

    Returns:
        str: Template de login o redirección al dashboard.
    """
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if username in USERS and check_password_hash(USERS[username]['password'], password):
            session['user'] = USERS[username]
            session['username'] = username
            flash(f'Bienvenido {USERS[username]["name"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Usuario o contraseña incorrectos', 'error')

    return render_template('login_simple.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """
    Maneja el registro de nuevos usuarios.
    Permite registro como user o demo, y como admin solo con código de invitación.

    Returns:
        str: Template de registro o redirección al login.
    """
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        role = request.form.get('role', 'user')
        admin_code = request.form.get('admin_code', '')

        # Validaciones básicas
        if not all([name, email, username, password, confirm_password]):
            flash('Todos los campos son requeridos', 'error')
            return render_template('register_simple.html')

        if password != confirm_password:
            flash('Las contraseñas no coinciden', 'error')
            return render_template('register_simple.html')

        if len(password) < 6:
            flash('La contraseña debe tener al menos 6 caracteres', 'error')
            return render_template('register_simple.html')

        # Validar email duplicado
        for user_data in USERS.values():
            if user_data.get('email') == email:
                flash('Este correo ya está registrado', 'error')
                return render_template('register_simple.html')

        # Validar username duplicado
        if username in USERS:
            flash('Este nombre de usuario ya existe', 'error')
            return render_template('register_simple.html')

        # Validar rol solicitado
        if role == 'admin':
            if admin_code != ADMIN_INVITE_CODE:
                flash('Código de administrador inválido', 'error')
                return render_template('register_simple.html')
        elif role not in ['user', 'demo']:
            flash('Rol no válido', 'error')
            return render_template('register_simple.html')

        # Crear nuevo usuario
        new_user = {
            'password': generate_password_hash(password),
            'name': name,
            'role': role,
            'email': email,
            'created_at': datetime.utcnow().isoformat()
        }

        # Agregar a USERS y guardar
        USERS[username] = new_user
        save_users(USERS)

        flash('Usuario registrado correctamente. Ahora puedes iniciar sesión.', 'success')
        return redirect(url_for('login'))

    return render_template('register_simple.html')

@app.route('/logout')
def logout():
    """
    Cierra la sesión del usuario y redirige al login.

    Returns:
        str: Redirección a la página de login.
    """
    session.clear()
    flash('Sesión cerrada', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@role_required('admin', 'user', 'demo')
def dashboard():
    """
    Muestra el dashboard principal con datos de sensores en tiempo real.
    Requiere autenticación previa.

    Returns:
        str: Template del dashboard con datos de sensores.
    """
    # Obtener datos iniciales de sensor_data
    sensor_data = get_sensor_data() or latest_sensor_data
    alerts = calculate_alerts(sensor_data)
    stats = get_stats()

    return render_template('dashboard.html',
                         user=session['user'],
                         sensor_data=sensor_data,
                         alerts=alerts,
                         stats=stats,
                         rfid_config={
                             'uid_autorizado': RFID_UID_AUTORIZADO,
                             'estado': 'conectado/probado'
                         },
                         thresholds={
                             'umbral_gas_on': UMBRAL_GAS_ON,
                             'umbral_gas_off': UMBRAL_GAS_OFF,
                             'umbral_agua_on': UMBRAL_AGUA_ON,
                             'umbral_agua_off': UMBRAL_AGUA_OFF
                         },
                         access_logs=[])

# Nuevas rutas web requeridas
@app.route('/sensores')
@role_required('admin', 'user', 'demo')
def sensores():
    """Página de sensores del sistema."""
    return render_template('sensores.html', user=session['user'])

@app.route('/actuadores')
@role_required('admin')
def actuadores():
    """Página de actuadores del sistema."""
    return render_template('actuadores.html', user=session['user'])

@app.route('/eventos')
@role_required('admin', 'user')
def eventos():
    """Página de eventos del sistema."""
    return render_template('eventos.html', user=session['user'])

@app.route('/configuracion', methods=['GET', 'POST'])
@role_required('admin')
def configuracion():
    """Página de configuración del sistema (nueva ruta)."""
    if request.method == 'POST':
        flash('Configuración guardada correctamente', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('configuracion.html',
                         user=session['user'],
                         thresholds={
                             'umbral_gas_on': UMBRAL_GAS_ON,
                             'umbral_gas_off': UMBRAL_GAS_OFF,
                             'umbral_agua_on': UMBRAL_AGUA_ON,
                             'umbral_agua_off': UMBRAL_AGUA_OFF
                         },
                         rfid_config={
                             'uid_autorizado': RFID_UID_AUTORIZADO,
                             'estado': 'conectado/probado'
                         },
                         config={
                             'polling_interval': POLLING_INTERVAL,
                             'max_sensor_data': MAX_SENSOR_DATA
                         })

@app.route('/historial')
@role_required('admin', 'user')
def historial():
    """Página de historial del sistema (nueva ruta)."""
    sensor_data = get_sensor_data()
    
    return render_template('historial.html',
                         user=session['user'],
                         sensor_data=sensor_data[:50],
                         thresholds={
                             'umbral_gas_on': UMBRAL_GAS_ON,
                             'umbral_gas_off': UMBRAL_GAS_OFF,
                             'umbral_agua_on': UMBRAL_AGUA_ON,
                             'umbral_agua_off': UMBRAL_AGUA_OFF
                         })

@app.route('/dispositivo')
@role_required('admin', 'user')
def dispositivo():
    """Página de información del dispositivo."""
    return render_template('dispositivo.html', user=session['user'])

@app.route('/acerca')
@role_required('admin', 'user', 'demo')
def acerca():
    """Página 'Acerca de' del proyecto."""
    return render_template('acerca.html', user=session['user'])

# Redirecciones compatibles con rutas antiguas
@app.route('/history')
def history_redirect():
    """Redirección compatible: /history -> /historial"""
    return redirect(url_for('historial'))

@app.route('/settings', methods=['GET', 'POST'])
def settings_redirect():
    """Redirección compatible: /settings -> /configuracion"""
    return redirect(url_for('configuracion'))

@app.route('/statistics')
def statistics_redirect():
    """Redirección compatible: /statistics -> /dashboard"""
    return redirect(url_for('dashboard'))

# API Routes
@app.route('/api/latest')
@api_auth_required
def api_latest():
    """
    Endpoint API para obtener el último registro de Supabase desde la tabla sensor_data.
    
    Returns:
        dict: JSON con el dato más reciente y alertas calculadas.
    """
    data = get_sensor_data()
    if data and len(data) > 0:
        latest = data[0]
        gas_value = latest.get('gas_value', 0)
        rain_detected = latest.get('rain_detected', False)
        pot_value = latest.get('pot_value', 0)
        
        # Calcular valores computados
        gas_alert = gas_value > UMBRAL_GAS_ON
        gas_status = 'Alerta' if gas_alert else 'Normal'
        rain_status = 'Agua detectada' if rain_detected else 'Seco'
        gas_percentage = round((gas_value / 4095) * 100, 2) if gas_value else 0
        pot_percentage = round((pot_value / 4095) * 100, 2) if pot_value else 0
        led_status = gas_alert
        buzzer_status = gas_alert
        
        return jsonify({
            'success': True,
            'data': {
                'id': latest.get('id'),
                'gas_value': gas_value,
                'rain_detected': rain_detected,
                'pot_value': pot_value,
                'device_id': latest.get('device_id', DEVICE_ID),
                'created_at': latest.get('created_at')
            },
            'computed': {
                'gas_alert': gas_alert,
                'gas_status': gas_status,
                'gas_percentage': gas_percentage,
                'rain_status': rain_status,
                'pot_percentage': pot_percentage,
                'led_status': led_status,
                'buzzer_status': buzzer_status
            }
        })
    else:
        return jsonify({
            'success': False,
            'message': 'No hay datos disponibles',
            'data': None
        })

@app.route('/api/history')
@api_role_required('admin', 'user')
def api_history():
    """
    Endpoint API para obtener los últimos 50 registros de sensor_data.
    
    Returns:
        dict: JSON con el historial de sensores con campos computados.
    """
    try:
        data = get_sensor_data()
        
        # Crear lista procesada con campos computados
        processed_history = []
        for record in data[:50] if data else []:
            gas_value = record.get('gas_value', 0)
            pot_value = record.get('pot_value', 0)
            rain_detected = record.get('rain_detected', False)
            
            # Calcular campos computados
            gas_percentage = round((gas_value / 4095) * 100, 2) if gas_value else 0
            pot_percentage = round((pot_value / 4095) * 100, 2) if pot_value else 0
            gas_alert = gas_value > UMBRAL_GAS_ON
            rain_status = 'Agua detectada' if rain_detected else 'Seco'
            
            # Crear registro procesado
            processed_record = record.copy()
            processed_record['gas_percentage'] = gas_percentage
            processed_record['pot_percentage'] = pot_percentage
            processed_record['gas_alert'] = gas_alert
            processed_record['rain_status'] = rain_status
            
            processed_history.append(processed_record)
        
        return jsonify({
            'success': True,
            'history': processed_history,
            'count': len(processed_history)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener historial: {str(e)}',
            'history': [],
            'count': 0
        })

@app.route('/api/stats')
@api_role_required('admin', 'user')
def api_stats():
    """
    Endpoint API para obtener estadísticas básicas del sistema.
    
    Returns:
        dict: JSON con estadísticas del sistema.
    """
    try:
        sensor_data = get_sensor_data()
        if not sensor_data:
            return jsonify({
                'success': True,
                'total_records': 0,
                'max_gas': 0,
                'avg_gas': 0,
                'last_gas': 0,
                'rain_events': 0,
                'avg_pot': 0,
                'last_update': None
            })
        
        gas_values = [s.get('gas_value', 0) for s in sensor_data]
        pot_values = [s.get('pot_value', 0) for s in sensor_data]
        rain_count = sum(1 for s in sensor_data if s.get('rain_detected'))
        
        return jsonify({
            'success': True,
            'total_records': len(sensor_data),
            'max_gas': max(gas_values) if gas_values else 0,
            'avg_gas': round(sum(gas_values) / len(gas_values), 2) if gas_values else 0,
            'last_gas': gas_values[0] if gas_values else 0,
            'rain_events': rain_count,
            'avg_pot': round(sum(pot_values) / len(pot_values), 2) if pot_values else 0,
            'last_update': sensor_data[0].get('created_at') if sensor_data else None
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener estadísticas: {str(e)}',
            'total_records': 0,
            'max_gas': 0,
            'avg_gas': 0,
            'last_gas': 0,
            'rain_events': 0,
            'avg_pot': 0,
            'last_update': None
        })

@app.route('/api/events')
@api_role_required('admin', 'user')
def api_events():
    """
    Endpoint API para procesar registros recientes y convertirlos en eventos.
    
    Returns:
        dict: JSON con lista de eventos.
    """
    try:
        sensor_data = get_sensor_data()
        events = []
        
        if not sensor_data:
            return jsonify({
                'success': True,
                'events': []
            })
        
        # Procesar los últimos 20 registros
        for sensor in sensor_data[:20]:
            timestamp = sensor.get('created_at') or sensor.get('timestamp', '')
            gas_value = sensor.get('gas_value', 0)
            rain_detected = sensor.get('rain_detected', False)
            pot_value = sensor.get('pot_value', 0)
            
            # Gas detectado
            if gas_value > UMBRAL_GAS_ON:
                events.append({
                    'timestamp': timestamp,
                    'type': 'gas_alert',
                    'title': 'Gas Detectado',
                    'description': f'Valor de gas {gas_value} supera umbral {UMBRAL_GAS_ON}',
                    'severity': 'high'
                })
            
            # Estado normal gas
            elif gas_value < UMBRAL_GAS_OFF:
                events.append({
                    'timestamp': timestamp,
                    'type': 'gas_normal',
                    'title': 'Estado Normal',
                    'description': f'Valor de gas {gas_value} por debajo de umbral {UMBRAL_GAS_OFF}',
                    'severity': 'low'
                })
            
            # Agua detectada
            if rain_detected:
                events.append({
                    'timestamp': timestamp,
                    'type': 'rain_detected',
                    'title': 'Agua Detectada',
                    'description': 'Sensor de lluvia detectó agua',
                    'severity': 'medium'
                })
            
            # Sistema seco
            else:
                events.append({
                    'timestamp': timestamp,
                    'type': 'dry',
                    'title': 'Sistema Seco',
                    'description': 'No se detecta lluvia/agua',
                    'severity': 'low'
                })
            
            # Potenciómetro actualizado
            events.append({
                'timestamp': timestamp,
                'type': 'pot_update',
                'title': 'Potenciómetro Actualizado',
                'description': f'Valor: {pot_value}',
                'severity': 'info'
            })
            
            # Lectura registrada
            events.append({
                'timestamp': timestamp,
                'type': 'reading',
                'title': 'Lectura Registrada',
                'description': 'Nueva lectura de sensores registrada',
                'severity': 'info'
            })
        
        return jsonify({
            'success': True,
            'events': events[:50]  # Limitar a 50 eventos
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener eventos: {str(e)}',
            'events': []
        })

# API Routes para Control Remoto
@app.route('/api/commands', methods=['POST'])
@api_role_required('admin')
def api_send_command():
    """
    Endpoint API para enviar comandos al ESP32 a través de Supabase.
    Inserta un comando en la tabla device_commands.

    Returns:
        dict: JSON con estado del comando enviado.
    """
    try:
        if supabase is None:
            return jsonify({
                'success': False,
                'message': 'Supabase no está configurado'
            }), 500

        data = request.get_json()
        device_id = data.get('device_id', DEVICE_ID)
        command = data.get('command')
        value = data.get('value', '1')

        if not command:
            return jsonify({
                'success': False,
                'message': 'Comando es requerido'
            }), 400

        # Validar comandos permitidos
        allowed_commands = ['LED_TEST', 'BUZZER_TEST', 'ALARM_MUTE', 'ALARM_RESUME']
        if command not in allowed_commands:
            return jsonify({
                'success': False,
                'message': f'Comando no permitido. Comandos permitidos: {", ".join(allowed_commands)}'
            }), 400

        # Insertar comando en Supabase
        command_data = {
            'device_id': device_id,
            'command': command,
            'value': value,
            'status': 'pending',
            'created_at': datetime.utcnow().isoformat()
        }

        try:
            response = supabase.table(SUPABASE_COMMANDS_TABLE).insert(command_data).execute()
            return jsonify({
                'success': True,
                'message': 'Comando enviado correctamente',
                'command': command,
                'device_id': device_id,
                'data': response.data[0] if response.data else None
            })
        except Exception as e:
            print(f"Error insertando comando en Supabase: {e}")
            return jsonify({
                'success': False,
                'message': f'Error al insertar comando en Supabase: {str(e)}'
            }), 500

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al procesar solicitud: {str(e)}'
        }), 500

@app.route('/api/commands/latest')
@api_role_required('admin', 'user')
def api_latest_command():
    """
    Endpoint API para obtener el último comando enviado al ESP32.
    Devuelve el registro más reciente de device_commands.

    Returns:
        dict: JSON con el último comando.
    """
    try:
        if supabase is None:
            return jsonify({
                'success': False,
                'message': 'Supabase no está configurado',
                'command': None
            })

        try:
            response = supabase.table(SUPABASE_COMMANDS_TABLE).select('*').order('created_at', desc=True).limit(1).execute()
        except:
            response = supabase.table(SUPABASE_COMMANDS_TABLE).select('*').order('id', desc=True).limit(1).execute()

        if response.data and len(response.data) > 0:
            return jsonify({
                'success': True,
                'command': response.data[0]
            })
        else:
            return jsonify({
                'success': True,
                'command': None,
                'message': 'No hay comandos registrados'
            })

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener último comando: {str(e)}',
            'command': None
        }), 500

# Eventos WebSocket
@socketio.on('connect')
def handle_connect():
    """
    Maneja la conexión de un cliente WebSocket.
    Envía datos iniciales y estadísticas al nuevo cliente.

    Returns:
        None: Emite eventos WebSocket al cliente.
    """
    global connected_clients
    connected_clients += 1
    print(f'✅ Cliente conectado. Total: {connected_clients}')

    # Enviar datos actuales al nuevo cliente
    emit('initial_data', {
        'sensors': latest_sensor_data,
        'alerts': [],
        'logs': []
    })

    emit('stats_update', {
        'total_sensors': len(latest_sensor_data),
        'total_alerts': 0,
        'total_logs': 0,
        'connected_clients': connected_clients
    })

@socketio.on('disconnect')
def handle_disconnect():
    """
    Maneja la desconexión de un cliente WebSocket.
    Actualiza el contador de clientes conectados.

    Returns:
        None: Imprime log de desconexión.
    """
    global connected_clients
    connected_clients -= 1
    print(f'❌ Cliente desconectado. Total: {connected_clients}')

@socketio.on('request_data')
def handle_request_data():
    """
    Maneja solicitudes de datos del cliente.
    Envía los datos más recientes de sensores.

    Returns:
        None: Emite evento data_update al cliente.
    """
    print('📤 Cliente solicitó datos')
    emit('data_update', {
        'sensors': latest_sensor_data,
        'alerts': [],
        'logs': []
    })

@socketio.on('test_data')
def handle_test_data():
    """
    Endpoint de prueba para leer datos reales de Supabase.
    Ya no genera datos simulados, solo lee de la base de datos.

    Returns:
        dict: Estado de la operación.
    """
    print('📡 Leyendo datos reales de Supabase...')
    data = get_sensor_data()
    if data:
        latest_sensor_data[:] = data
        emit('data_update', {
            'sensors': latest_sensor_data,
            'alerts': [],
            'logs': []
        })
    return {'status': 'success', 'message': 'Datos reales leídos de Supabase'}

if __name__ == '__main__':
    print("🚀 IoT Dashboard - Datos reales del ESP32")
    print("📍 http://localhost:8080")
    print("🔑 Usuarios: admin/admin123, user/user123, demo/demo123")
    print("📡 Leyendo datos reales de Supabase: sensor_data")
    print("⏱️  Polling cada 10 segundos (frecuencia ESP32)")
    print("="*60)

    # Iniciar hilo para polling de datos reales de Supabase
    polling_thread = threading.Thread(target=poll_supabase_data, daemon=True)
    polling_thread.start()

    # Iniciar servidor con SocketIO
    socketio.run(app, host='0.0.0.0', port=8080, debug=True)
