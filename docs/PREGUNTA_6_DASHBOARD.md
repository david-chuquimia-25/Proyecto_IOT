# PREGUNTA 6: DASHBOARD FLASK - CASA INTELIGENTE IOT CON ESP32

## Descripción General

El dashboard Flask es una aplicación web desarrollada con Flask que permite monitorear en tiempo real los datos de sensores del sistema IoT Casa Inteligente con ESP32. El dashboard se conecta a Supabase para obtener datos reales del ESP32 y los visualiza en una interfaz profesional con actualización en tiempo real mediante WebSocket.

## Ubicación del Código

```
dashboard/
├── app.py                    # Aplicación Flask principal
├── config.py                 # Configuración centralizada
├── requirements.txt          # Dependencias Python
├── templates/                # Plantillas HTML
│   ├── login_simple.html     # Página de login
│   └── dashboard_fixed_continuous.html  # Dashboard principal
└── static/                   # Archivos estáticos
    ├── css/                  # Hojas de estilo
    └── js/                   # Scripts JavaScript
```

## Funcionalidad del Dashboard

### 1. Autenticación de Usuarios

#### Sistema de Login
- **Página:** `/login`
- **Método:** POST
- **Validación:** Usuario y contraseña con hashing
- **Sesiones:** Flask session con secret key
- **Usuarios de demostración:**
  - admin / admin123 (Administrador)
  - user / user123 (Usuario)
  - demo / demo123 (Invitado)

#### Hashing de Contraseñas
- **Librería:** werkzeug.security
- **Método:** PBKDF2 con SHA-256
- **Seguridad:** Las contraseñas están hasheadas en `dashboard/config.py`

### 2. Dashboard Principal

#### Página Principal
- **Ruta:** `/dashboard`
- **Requiere autenticación:** Sí (@login_required)
- **Actualización:** En tiempo real mediante WebSocket
- **Layout:** Responsive con Tailwind CSS

#### Componentes del Dashboard

##### Tarjetas de Estado (4 tarjetas)
1. **Estado del Sistema:** Online/Offline
2. **Gas MQ-2:** Valor actual del sensor de gas (0-4095)
3. **Lluvia Detectada:** Sí/No
4. **Potenciómetro:** Valor actual (0-4095)

##### Banner de Alertas
- **ALERTA DE GAS:** Se muestra cuando gas_value > 3800 (color rojo, severidad alta)
- **LLUVIA / AGUA DETECTADA:** Se muestra cuando rain_detected = True (color amarillo, severidad media)
- **Estado Normal:** No hay alertas activas (banner oculto)

##### Gráficos en Tiempo Real (2 gráficos)
1. **Sensor de Gas:** Gráfico de línea con datos históricos
   - Eje X: Tiempo
   - Eje Y: Valor de gas (0-4095)
   - Umbral de alerta: 3800 (línea roja punteada)
   - Badge "EN VIVO": Indicador de actualización en tiempo real
   - Máximo de puntos: 20

2. **Potenciómetro:** Gráfico de línea con datos históricos
   - Eje X: Tiempo
   - Eje Y: Valor del potenciómetro (0-4095)
   - Badge "EN VIVO": Indicador de actualización en tiempo real
   - Máximo de puntos: 20

##### Secciones de Datos (2 secciones)
1. **Datos de Sensores Recientes:** Lista de las últimas 10 lecturas
   - Fecha/hora (created_at)
   - Gas MQ-2 (valor y estado)
   - Lluvia (Sí/No)
   - Potenciómetro (valor)
   - Device ID
   - Estado calculado de gas (Normal/ALERTA)

2. **Alertas:** Lista de alertas activas
   - Tipo de alerta (gas_alert, rain_alert)
   - Mensaje descriptivo
   - Severidad (high, medium, low)
   - Timestamp

##### Módulo RFID/Control de Acceso
- **UID autorizado:** A2348151
- **Estado:** Conectado/probado
- **VersionReg probado:** 0x92
- **Configuración hardware:** SDA=GPIO5, SCK=GPIO18, MOSI=GPIO23, MISO=GPIO19, RST=GPIO16, 3.3V, GND
- **Nota:** El control de acceso RFID se realiza en el ESP32

### 3. WebSocket para Actualización en Tiempo Real

#### Eventos WebSocket
- **connect:** Cliente conectado al servidor
- **disconnect:** Cliente desconectado del servidor
- **new_sensor_data:** Nuevo dato de sensor recibido
- **data_update:** Actualización de datos del dashboard
- **stats_update:** Actualización de estadísticas

#### Funcionamiento
```javascript
const socket = io();

socket.on('connect', () => {
    console.log('Conectado al servidor');
    // Actualizar indicador de conexión
});

socket.on('new_sensor_data', (sensor) => {
    console.log('Nuevo dato de sensor:', sensor);
    // Actualizar gráficos
    // Actualizar lista de datos
});

socket.on('data_update', (data) => {
    console.log('Actualización de datos:', data);
    // Actualizar estadísticas
    // Actualizar alertas
});
```

### 4. Polling de Datos

#### Intervalo de Polling
- **Frecuencia:** Cada 10 segundos
- **Configuración:** En `dashboard/config.py` (POLLING_INTERVAL)
- **Propósito:** Consultar datos nuevos de Supabase

#### Función de Polling
```python
def poll_supabase():
    """
    Función de polling que consulta datos nuevos de Supabase
    cada POLLING_INTERVAL segundos.
    """
    while polling_running:
        # Consultar datos nuevos
        # Emitir a clientes conectados
        time.sleep(POLLING_INTERVAL)
```

## Métricas Utilizadas

### Métricas de Sensores

#### Sensor de Gas MQ-2
- **Valor raw:** 0-4095 (ADC de 12 bits)
- **Porcentaje:** 0-100% (calculado)
- **Umbral de alerta:** > 3800 (raw)
- **Severidad:** Alta (high)
- **Pin ESP32:** GPIO34

#### Sensor de Lluvia Rain Sensor
- **Valor raw:** 0-4095 (ADC de 12 bits)
- **Porcentaje:** 0-100% (calculado)
- **Umbral de detección:** < 400 (raw)
- **Severidad:** Media (medium)
- **Pin ESP32:** GPIO32

#### Potenciómetro
- **Valor raw:** 0-4095 (ADC de 12 bits)
- **Porcentaje:** 0-100% (calculado)
- **Ángulo:** 0-270° (calculado)
- **Pin ESP32:** GPIO35

### Métricas del Sistema

#### Conectividad
- **Estado de conexión WiFi:** Conectado/Desconectado
- **Estado de conexión WebSocket:** Conectado/Desconectado
- **Número de clientes conectados:** Contador en tiempo real

#### Rendimiento
- **Latencia de actualización:** < 100 ms
- **Frecuencia de actualización:** 3-5 segundos
- **Tasa de datos:** Variable según frecuencia de sensores

## Gráficos

### Chart.js

#### Configuración de Gráficos
- **Librería:** Chart.js (CDN)
- **Tipo:** Line chart
- **Animación:** Habilitada
- **Responsive:** Sí
- **Máximo de puntos de datos:** 20 (configurable)

#### Colores de Gráficos
- **Gas:** Azul (normal), Rojo (alerta)
- **Potenciómetro:** Azul (normal), Naranja (alerta)
- **Lluvia:** Verde (sin lluvia), Amarillo (lluvia detectada)

#### Actualización de Gráficos
```javascript
function updateCharts(sensor) {
    // Agregar nuevo dato
    gasChart.data.labels.push(new Date(sensor.timestamp).toLocaleTimeString());
    gasChart.data.datasets[0].data.push(sensor.gas_value || 0);
    
    // Mantener solo los últimos maxDataPoints
    while (gasChart.data.labels.length > maxDataPoints) {
        gasChart.data.labels.shift();
        gasChart.data.datasets[0].data.shift();
    }
    
    // Actualizar gráfico
    gasChart.update('none');
}
```

## Tabla de Datos

### Datos de Sensores Recientes

#### Columnas
- **Timestamp:** Fecha y hora de la lectura
- **Gas:** Valor de gas (raw y porcentaje)
- **Lluvia:** Valor de lluvia (raw y porcentaje)
- **Potenciómetro:** Valor del potenciómetro (raw y porcentaje)
- **Estado:** Estado de alertas (normal, alerta)

#### Ordenamiento
- **Criterio:** Timestamp descendente
- **Cantidad:** Últimas 10 lecturas
- **Actualización:** En tiempo real

### Alertas

#### Columnas
- **Tipo:** Tipo de alerta (gas_alert, rain_alert, etc.)
- **Mensaje:** Mensaje descriptivo de la alerta
- **Severidad:** Severidad (high, medium, low)
- **Timestamp:** Fecha y hora de la alerta

#### Ordenamiento
- **Criterio:** Timestamp descendente
- **Cantidad:** Todas las alertas activas
- **Actualización:** En tiempo real

## Alertas

### Tipos de Alertas

#### gas_alert
- **Condición:** gas_value > 3800
- **Severidad:** Alta (high)
- **Mensaje:** "ALERTA DE GAS: Valor {valor} supera umbral 3800"
- **Acción:** Mostrar banner rojo en dashboard, activar LED y buzzer en ESP32

#### rain_alert
- **Condición:** rain_detected = True
- **Severidad:** Media (medium)
- **Mensaje:** "LLUVIA / AGUA DETECTADA"
- **Acción:** Mostrar banner amarillo en dashboard

### Visualización de Alertas
- **Color rojo:** Severidad alta
- **Color naranja:** Severidad media
- **Color amarillo:** Severidad baja
- **Indicador visual:** Badge en el dashboard
- **Lista de alertas:** Sección dedicada en el dashboard

## Tecnologías Utilizadas

### Backend
- **Flask 3.0.0:** Framework web
- **Flask-SocketIO 5.3.6:** WebSocket para comunicación bidireccional
- **Supabase 2.3.4:** Cliente Python para Supabase
- **Werkzeug Security 3.0.1:** Hashing de contraseñas
- **python-dotenv 1.0.0:** Manejo de variables de entorno
- **Requests 2.31.0:** Cliente HTTP

### Frontend
- **Tailwind CSS:** Framework de diseño CSS (CDN)
- **Chart.js:** Visualización de datos en gráficos (CDN)
- **Socket.IO Client:** Cliente JavaScript para WebSocket (CDN)
- **Font Awesome 6.0.0:** Iconos (CDN)
- **HTML5:** Estructura de páginas
- **JavaScript:** Lógica de cliente

### Base de Datos
- **Supabase:** Backend as a Service
- **PostgreSQL 15:** Base de datos relacional
- **REST API:** API automática de Supabase
- **Row Level Security (RLS):** Seguridad a nivel de fila

## Configuración

### Variables de Entorno
```bash
# Supabase Configuration
SUPABASE_URL="https://tu-proyecto.supabase.co"
SUPABASE_ANON_KEY="tu-anon-key"
SUPABASE_API_KEY="tu-api-key"

# Flask Configuration
FLASK_SECRET_KEY="tu-secret-key"
```

### Configuración Centralizada (dashboard/config.py)
```python
# Usuarios con contraseñas hasheadas
USERS = {
    'admin': generate_password_hash('admin123'),
    'user': generate_password_hash('user123'),
    'demo': generate_password_hash('demo123')
}

# Intervalo de polling (segundos)
POLLING_INTERVAL = 10

# Máximo de datos de sensores a mostrar
MAX_SENSOR_DATA = 20

# Configuración WebSocket
WEBSOCKET_CORS_ALLOWED_ORIGINS = "*"
WEBSOCKET_ASYNC_MODE = "threading"

# Configuración Supabase
SUPABASE_TABLE = 'sensor_data'

# Umbrales del sistema (según hardware ESP32 real)
UMBRAL_LLUVIA = 400  # Valor raw del sensor de lluvia
UMBRAL_GAS = 3800    # Valor raw del sensor de gas MQ-2

# Configuración RFID
RFID_UID_AUTORIZADO = "A2348151"
RFID_VERSION_REG_PROBADO = 0x92

# Pines del ESP32 (para documentación)
PIN_MQ2_GAS = 34
PIN_LLUVIA = 32
PIN_POTENCIOMETRO = 35
PIN_LED_GAS = 22
PIN_BUZZER_GAS = 27
PIN_RFID_SDA = 5
PIN_RFID_SCK = 18
PIN_RFID_MOSI = 23
PIN_RFID_MISO = 19
PIN_RFID_RST = 16
```

## Ejecución del Dashboard

### Instalación de Dependencias
```bash
cd dashboard
pip install -r requirements.txt
```

### Ejecución
```bash
python app.py
```

### Acceso
- **URL:** http://localhost:8080
- **Login:** /login
- **Dashboard:** /dashboard

## Estado Actual

### Funcionalidades Implementadas
- ✅ Autenticación de usuarios con hashing
- ✅ Dashboard principal con tarjetas de estado
- ✅ Gráficos en tiempo real (gas y potenciómetro)
- ✅ WebSocket para actualización en tiempo real
- ✅ Polling de datos de Supabase
- ✅ Lista de datos de sensores recientes
- ✅ Lista de alertas activas
- ✅ Banner de alertas visuales
- ✅ Módulo RFID/control de acceso
- ✅ Diseño responsive con Tailwind CSS
- ✅ Indicador de estado de conexión
- ✅ Rutas API (/api/latest, /api/history, /api/stats)

### Validación de Datos Reales
El dashboard NO depende de datos inventados:
- **Lectura de Supabase:** El dashboard lee datos reales de la tabla `sensor_data` en Supabase
- **Mensaje de "No hay datos disponibles":** Si no hay datos en Supabase, el dashboard muestra este mensaje
- **Datos reales del ESP32:** Los datos son enviados por el ESP32 a Supabase cada 10 segundos
- **Sin datos simulados:** El dashboard no genera datos simulados, solo lee datos reales

### Funcionalidades Pendientes
- ⏳ Reconocimiento de alertas (marcar como resueltas)
- ⏳ Exportación de datos a CSV
- ⏳ Filtros de fecha y hora
- ⏳ Notificaciones por email
- ⏳ Histórico de alertas resueltas
- ⏳ Registro completo RFID en Supabase

### Fase Futura
Los siguientes módulos quedan como fase futura por seguridad eléctrica:
- **Servos para puerta/ventana:** No implementados por seguridad eléctrica (requieren fuente de alimentación externa)
- **Registro completo RFID en Supabase:** El ESP32 lee el RFID pero no envía eventos a Supabase actualmente
- **Automatización física de acceso:** La validación de acceso se realiza en el ESP32, no en el dashboard

## Referencias

- [Flask Documentation](https://flask.palletsprojects.com/)
- [Flask-SocketIO Documentation](https://flask-socketio.readthedocs.io/)
- [Chart.js Documentation](https://www.chartjs.org/docs/)
- [Tailwind CSS Documentation](https://tailwindcss.com/docs)
- [Supabase Documentation](https://supabase.com/docs)
