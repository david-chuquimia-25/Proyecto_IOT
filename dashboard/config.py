"""
Archivo de configuración del proyecto IoT Dashboard.
Contiene constantes y configuraciones centralizadas para el sistema Smart Home IoT.
"""

import os
import json
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash

# Cargar variables de entorno
load_dotenv()

# Ruta del archivo de usuarios
USERS_FILE = os.path.join(os.path.dirname(__file__), 'data', 'users.json')

# Función para cargar usuarios desde JSON
def load_users():
    """Carga usuarios desde el archivo JSON o usa valores por defecto."""
    try:
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, 'r') as f:
                data = json.load(f)
                users_dict = {}
                for user in data.get('users', []):
                    users_dict[user['username']] = {
                        'password': user['password'],
                        'name': user['name'],
                        'role': user['role'],
                        'email': user.get('email', ''),
                        'created_at': user.get('created_at', '')
                    }
                
                # Verificar y reparar usuarios base
                base_users_config = {
                    'admin': {
                        'password': 'admin123',
                        'name': 'Administrador',
                        'role': 'admin',
                        'email': 'admin@localhost',
                        'created_at': '2024-01-01T00:00:00Z'
                    },
                    'user': {
                        'password': 'user123',
                        'name': 'Usuario',
                        'role': 'user',
                        'email': 'user@localhost',
                        'created_at': '2024-01-01T00:00:00Z'
                    },
                    'demo': {
                        'password': 'demo123',
                        'name': 'Demo',
                        'role': 'demo',
                        'email': 'demo@localhost',
                        'created_at': '2024-01-01T00:00:00Z'
                    }
                }
                
                updated = False
                for username, user_config in base_users_config.items():
                    if username not in users_dict:
                        # Agregar usuario base si falta
                        users_dict[username] = {
                            'password': generate_password_hash(user_config['password']),
                            'name': user_config['name'],
                            'role': user_config['role'],
                            'email': user_config['email'],
                            'created_at': user_config['created_at']
                        }
                        updated = True
                        print(f"✅ Usuario base '{username}' agregado automáticamente")
                    else:
                        # Verificar si el hash es válido
                        current_user = users_dict[username]
                        try:
                            if not check_password_hash(current_user['password'], user_config['password']):
                                # Hash inválido, reparar
                                users_dict[username]['password'] = generate_password_hash(user_config['password'])
                                users_dict[username]['role'] = user_config['role']
                                users_dict[username]['name'] = user_config['name']
                                users_dict[username]['email'] = user_config['email']
                                updated = True
                                print(f"🔧 Usuario base '{username}' reparado (hash actualizado)")
                        except Exception as e:
                            # Error al verificar hash, reparar
                            users_dict[username]['password'] = generate_password_hash(user_config['password'])
                            users_dict[username]['role'] = user_config['role']
                            users_dict[username]['name'] = user_config['name']
                            users_dict[username]['email'] = user_config['email']
                            updated = True
                            print(f"🔧 Usuario base '{username}' reparado (error de hash: {e})")
                
                # Guardar si se repararon usuarios base
                if updated:
                    save_users(users_dict)
                
                return users_dict
    except Exception as e:
        print(f"⚠️ Error cargando usuarios desde JSON: {e}")
    
    # Fallback a usuarios por defecto si no existe el archivo
    return {
        'admin': {
            'password': generate_password_hash('admin123'),
            'name': 'Administrador',
            'role': 'admin',
            'email': 'admin@localhost',
            'created_at': '2024-01-01T00:00:00Z'
        },
        'user': {
            'password': generate_password_hash('user123'),
            'name': 'Usuario',
            'role': 'user',
            'email': 'user@localhost',
            'created_at': '2024-01-01T00:00:00Z'
        },
        'demo': {
            'password': generate_password_hash('demo123'),
            'name': 'Demo',
            'role': 'demo',
            'email': 'demo@localhost',
            'created_at': '2024-01-01T00:00:00Z'
        }
    }

# Función para guardar usuarios en JSON
def save_users(users_dict):
    """Guarda usuarios en el archivo JSON."""
    try:
        users_list = []
        for username, user_data in users_dict.items():
            users_list.append({
                'username': username,
                'password': user_data['password'],
                'name': user_data['name'],
                'role': user_data['role'],
                'email': user_data.get('email', ''),
                'created_at': user_data.get('created_at', '')
            })
        
        with open(USERS_FILE, 'w') as f:
            json.dump({'users': users_list}, f, indent=2)
        return True
    except Exception as e:
        print(f"⚠️ Error guardando usuarios en JSON: {e}")
        return False

# Inicializar usuarios
USERS = load_users()

# Si el archivo no existe, crearlo con usuarios por defecto
if not os.path.exists(USERS_FILE):
    print("📝 Creando archivo users.json con usuarios por defecto...")
    save_users(USERS)

# Configuración de Supabase
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_ANON_KEY') or os.getenv('SUPABASE_KEY')
SUPABASE_TABLE = "sensor_data"
SUPABASE_COMMANDS_TABLE = "device_commands"
DEVICE_ID = "esp32_001"

# Configuración de Flask
SECRET_KEY = os.getenv('SECRET_KEY', 'iot-dashboard-secret-key-change-in-production')
ADMIN_INVITE_CODE = os.getenv('ADMIN_INVITE_CODE', 'ADMIN_SECRET_CHANGE_ME')

# Configuración de polling de datos
POLLING_INTERVAL = 10  # segundos
MAX_SENSOR_DATA = 20  # cantidad máxima de registros a mantener

# Configuración de WebSocket
WEBSOCKET_CORS_ALLOWED_ORIGINS = "*"
WEBSOCKET_ASYNC_MODE = 'threading'

# Umbrales del sistema (según hardware ESP32 real - Modelo de detección por umbrales con histéresis)
# Gas MQ-2
UMBRAL_GAS_ON = 1000   # Gas detectado si gas_value > 1000
UMBRAL_GAS_OFF = 950   # Estado normal si gas_value < 950

# Agua / Lluvia
UMBRAL_AGUA_ON = 2800  # Agua detectada si lectura < 2800
UMBRAL_AGUA_OFF = 3200 # Estado seco si lectura > 3200

# Pines del ESP32 (según circuito real)
PIN_MQ2_GAS = 32          # Sensor MQ-2 AO -> GPIO32
PIN_AGUA = 34             # Sensor de agua/lluvia AO -> GPIO34
PIN_POTENCIOMETRO = 35    # Potenciómetro -> GPIO35
PIN_LED_GAS = 22          # LED de alerta -> GPIO22
PIN_BUZZER = 27           # Buzzer/timbre -> GPIO27
PIN_BOTON = 25            # Botón/timbre -> GPIO25

# Pines RFID RC522
PIN_RFID_SDA = 5          # SDA / SS -> GPIO5
PIN_RFID_SCK = 18         # SCK -> GPIO18
PIN_RFID_MOSI = 23        # MOSI -> GPIO23
PIN_RFID_MISO = 19        # MISO -> GPIO19
PIN_RFID_RST = 16         # RST -> GPIO16

# Configuración RFID
RFID_UID_AUTORIZADO = "3CB70939"
RFID_VERSION_REG_PROBADO = 0x92
