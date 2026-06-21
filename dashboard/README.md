# Dashboard Flask - Casa Inteligente IoT con ESP32

Dashboard web en tiempo real para monitorear sensores IoT conectados a ESP32 con Supabase como backend.

## Descripción del Proyecto

Este dashboard Flask permite monitorear en tiempo real los datos de sensores de un sistema IoT de casa inteligente. El sistema consiste en un ESP32 que envía datos de sensores a Supabase, y este dashboard Flask se conecta a Supabase para visualizar los datos en tiempo real.

## Componentes del Sistema

### Hardware ESP32
- **Sensor MQ-2 de gas:** Conectado a GPIO34
- **Sensor de lluvia/agua:** Conectado a GPIO32
- **Potenciómetro:** Conectado a GPIO35
- **LED rojo de alerta de gas:** Conectado a GPIO22
- **Buzzer de alerta de gas:** Conectado a GPIO27
- **RFID RC522 para control de acceso:**
  - SDA/SS -> GPIO5
  - SCK -> GPIO18
  - MOSI -> GPIO23
  - MISO -> GPIO19
  - RST -> GPIO16
  - 3.3V -> 3.3V
  - GND -> GND

### Umbrales del Sistema
- **UMBRAL_LLUVIA = 400** (Valor raw del sensor de lluvia)
- **UMBRAL_GAS = 3800** (Valor raw del sensor de gas MQ-2)

### RFID
- **UID autorizado:** A2348151
- **Estado:** Conectado/probado
- **VersionReg probado:** 0x92

## Arquitectura IoT

```
ESP32 (MicroPython)
    ↓ WiFi
Supabase (PostgreSQL)
    ↓ REST API
Flask Dashboard (Python)
    ↓ WebSocket
Navegador Web (Usuario)
```

## Instalación

### Requisitos Previos
- Python 3.8 o superior
- pip (gestor de paquetes de Python)
- Cuenta en Supabase con proyecto creado
- Tabla `sensor_data` en Supabase

### Instalación de Dependencias

```bash
cd dashboard
pip install -r requirements.txt
```

### Configuración de Variables de Entorno

1. Copiar el archivo de ejemplo:
```bash
cp ../.env.example ../.env
```

2. Editar `.env` con tus credenciales reales:
```bash
nano ../.env
```

3. Completar las siguientes variables:
```bash
# Configuración de Supabase
SUPABASE_URL=https://tu-proyecto.supabase.co
SUPABASE_ANON_KEY=tu-anon-key
SUPABASE_SERVICE_KEY=tu-service-key
SUPABASE_API_KEY=tu-api-key

# Configuración WiFi para ESP32
WIFI_SSID=tu-wifi-ssid
WIFI_PASSWORD=tu-wifi-password

# Configuración Flask
FLASK_SECRET_KEY=tu-secret-key
```

## Ejecución

### Iniciar el Servidor Flask

```bash
python app.py
```

El dashboard estará disponible en: `http://localhost:8080`

### Credenciales de Acceso

- **admin / admin123** (Administrador)
- **user / user123** (Usuario)
- **demo / demo123** (Invitado)

## Funcionalidades del Dashboard

### Tarjetas de Estado
- **Estado del Sistema:** Online/Offline
- **Gas MQ-2:** Valor actual del sensor de gas
- **Lluvia Detectada:** Sí/No
- **Potenciómetro:** Valor actual del potenciómetro

### Alertas Visuales
- **ALERTA DE GAS:** Se muestra cuando gas_value > 3800 (color rojo)
- **LLUVIA / AGUA DETECTADA:** Se muestra cuando rain_detected = True (color amarillo)
- **Estado Normal:** No hay alertas activas (color verde)

### Gráficos en Tiempo Real
- **Sensor de Gas:** Gráfico de línea con datos históricos (máximo 20 puntos)
- **Potenciómetro:** Gráfico de línea con datos históricos (máximo 20 puntos)
- **Umbral de Gas:** Línea roja punteada en el gráfico de gas

### Tabla de Historial
- Muestra los últimos 10 registros de sensores
- Incluye: fecha/hora, gas, lluvia, potenciómetro, device_id
- Indica estado de alerta para cada lectura

### Control de Acceso RFID
- Muestra UID autorizado: A2348151
- Estado del módulo RFID: conectado/probado
- Configuración hardware de pines

## Rutas API

### GET /api/latest
Obtiene el dato más reciente de sensores.

**Respuesta:**
```json
{
  "latest": {
    "id": 1,
    "gas_value": 3500,
    "rain_detected": false,
    "pot_value": 2000,
    "device_id": "esp32_001",
    "created_at": "2024-01-01T12:00:00"
  },
  "alerts": [],
  "status": "success"
}
```

### GET /api/history
Obtiene el historial de sensores.

**Respuesta:**
```json
{
  "history": [...],
  "count": 20,
  "status": "success"
}
```

### GET /api/stats
Obtiene estadísticas del sistema.

**Respuesta:**
```json
{
  "stats": {
    "total_readings": 20,
    "latest_gas": 3500,
    "latest_rain": false,
    "latest_pot": 2000,
    "gas_alert": false,
    "rain_alert": false,
    "system_status": "online",
    "last_update": "2024-01-01T12:00:00"
  },
  "rfid_config": {
    "uid_autorizado": "A2348151",
    "estado": "conectado/probado"
  },
  "thresholds": {
    "umbral_lluvia": 400,
    "umbral_gas": 3800
  },
  "status": "success"
}
```

## Estructura del Proyecto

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

## Configuración de Supabase

### Tabla sensor_data

La tabla `sensor_data` debe tener la siguiente estructura:

| Columna | Tipo | Descripción |
|---------|------|-------------|
| id | bigint | Identificador único (auto-incremental) |
| gas_value | integer | Valor del sensor de gas (0-4095) |
| rain_detected | boolean | Estado de detección de lluvia |
| pot_value | integer | Valor del potenciómetro (0-4095) |
| device_id | text | ID del dispositivo ESP32 |
| created_at | timestamp | Fecha y hora de creación |

### Row Level Security (RLS)

Asegúrate de configurar las políticas RLS en Supabase para permitir acceso público a la tabla `sensor_data` para lectura.

## Cómo Probar Sensores

### Sensor de Gas MQ-2
1. Acerca una fuente de gas al sensor MQ-2
2. Observa el valor de gas en el dashboard
3. Si el valor supera 3800, se activará la alerta de gas

### Sensor de Lluvia
1. Aplica agua al sensor de lluvia
2. Observa el estado de lluvia en el dashboard
3. Se mostrará "LLUVIA / AGUA DETECTADA" cuando se detecte agua

### Potenciómetro
1. Gira el potenciómetro
2. Observa el valor en el dashboard
3. El gráfico del potenciómetro se actualizará en tiempo real

### RFID
1. Acerca el llavero autorizado (UID: A2348151) al lector RFID
2. El ESP32 detectará el UID y validará el acceso
3. El dashboard muestra la configuración RFID pero el control de acceso se realiza en el ESP32

## Interpretación de Alertas

### Alerta de Gas (Severidad: Alta)
- **Condición:** gas_value > 3800
- **Acción:** El ESP32 activa LED y buzzer
- **Dashboard:** Muestra banner rojo con "ALERTA DE GAS"

### Alerta de Lluvia (Severidad: Media)
- **Condición:** rain_detected = True
- **Acción:** El ESP32 detecta agua
- **Dashboard:** Muestra banner amarillo con "LLUVIA / AGUA DETECTADA"

### Estado Normal
- **Condición:** No hay alertas activas
- **Dashboard:** No muestra banner de alertas

## Módulos Implementados

- ✅ Lectura de sensores en tiempo real
- ✅ Alertas visuales de gas y lluvia
- ✅ Gráficos históricos de sensores
- ✅ Tabla de historial de datos
- ✅ Control de acceso RFID (configuración)
- ✅ Autenticación de usuarios
- ✅ WebSocket para actualización en tiempo real
- ✅ Rutas API para integración

## Fase Futura

Los siguientes módulos quedan como fase futura por seguridad eléctrica:

- **Servos para puerta/ventana:** No implementados por seguridad eléctrica (requieren fuente de alimentación externa)
- **Registro completo RFID en Supabase:** El ESP32 lee el RFID pero no envía eventos a Supabase actualmente
- **Automatización física de acceso:** La validación de acceso se realiza en el ESP32, no en el dashboard

## Seguridad

- Las contraseñas de usuarios están hasheadas usando werkzeug.security
- Las credenciales de Supabase se almacenan en variables de entorno (.env)
- No se exponen claves sensibles en el código
- El dashboard requiere autenticación para acceder

## Solución de Problemas

### No hay datos en el dashboard
- Verifica que el ESP32 esté enviando datos a Supabase
- Verifica que las credenciales de Supabase sean correctas en .env
- Verifica que la tabla `sensor_data` exista en Supabase

### Error de conexión a Supabase
- Verifica la URL de Supabase en .env
- Verifica que las claves de API sean válidas
- Verifica que las políticas RLS permitan acceso

### Gráficos no se actualizan
- Verifica que WebSocket esté conectado (indicador verde)
- Verifica que el ESP32 esté enviando datos cada 10 segundos
- Recarga la página del dashboard

## Referencias

- [Flask Documentation](https://flask.palletsprojects.com/)
- [Flask-SocketIO Documentation](https://flask-socketio.readthedocs.io/)
- [Supabase Documentation](https://supabase.com/docs)
- [Chart.js Documentation](https://www.chartjs.org/docs/)
- [Tailwind CSS Documentation](https://tailwindcss.com/docs)
