# PREGUNTA 5: DESARROLLO DEL SCRIPT EN MICROPYTHON

## ⚠️ IMPORTANTE

**NO modificar el código MicroPython final que se cargará en Thonny.**

El código final de MicroPython se trabajará por separado. Este documento es solo de referencia y explicación de lo que el script debe hacer.

## Ubicación del Código de Referencia

```
esp32/main_REFERENCIA.py
esp32/config.example.py
esp32/README_ESP32.md
```

## Descripción del Script MicroPython

El script MicroPython se ejecuta en el ESP32 y tiene como objetivo:

1. Leer sensores físicos (MQ-2, Rain Sensor, Potenciómetro)
2. Convertir valores raw a porcentajes
3. Detectar alertas
4. Conectarse a WiFi
5. Enviar datos a Supabase
6. Manejar errores
7. Preparar servos para fase final

## Funcionalidades del Script

### 1. Lectura de Sensores

#### Sensor de Gas MQ-2
- **Pin:** GPIO 32 (ADC1_CH4)
- **Resolución:** 12 bits (0-4095)
- **Conversión:** Raw a porcentaje (0-100%)
- **Umbral de alerta:** > 500 (raw)

```python
# Ejemplo de código de referencia
gas_raw = machine.ADC(machine.Pin(32))
gas_value = gas_raw.read()
gas_percentage = (gas_value / 4095) * 100
```

#### Sensor de Lluvia Rain Sensor
- **Pin:** GPIO 33 (ADC1_CH5)
- **Resolución:** 12 bits (0-4095)
- **Conversión:** Raw a porcentaje (0-100%)
- **Detección:** < 2000 = lluvia detectada

```python
# Ejemplo de código de referencia
rain_raw = machine.ADC(machine.Pin(33))
rain_value = rain_raw.read()
rain_percentage = (rain_value / 4095) * 100
rain_detected = rain_value < 2000
```

#### Potenciómetro
- **Pin:** GPIO 34 (ADC1_CH6)
- **Resolución:** 12 bits (0-4095)
- **Conversión:** Raw a porcentaje (0-100%) y ángulo (0-270°)

```python
# Ejemplo de código de referencia
pot_raw = machine.ADC(machine.Pin(34))
pot_value = pot_raw.read()
pot_percentage = (pot_value / 4095) * 100
pot_angle = (pot_value / 4095) * 270
```

### 2. Conversión de Valores

#### Fórmulas de Conversión

**Gas MQ-2:**
```
gas_percentage = (gas_raw / 4095) * 100
```

**Rain Sensor:**
```
rain_percentage = (rain_raw / 4095) * 100
rain_detected = rain_raw < 2000
```

**Potenciómetro:**
```
pot_percentage = (pot_raw / 4095) * 100
pot_angle = (pot_raw / 4095) * 270
```

### 3. Detección de Alertas

#### Alerta de Gas
- **Condición:** gas_raw > 500
- **Acción:** Enviar alerta a Supabase
- **Severidad:** Alta

#### Alerta de Lluvia
- **Condición:** rain_detected = True
- **Acción:** Enviar alerta a Supabase
- **Severidad:** Media

#### Alerta de Potenciómetro
- **Condición:** pot_raw > 3000
- **Acción:** Enviar alerta a Supabase
- **Severidad:** Media (opcional)

### 4. Conexión WiFi

#### Configuración
- **SSID:** AXS_2.4G_SXkUj6
- **Password:** 552wjcUK
- **Protocolo:** IEEE 802.11 b/g/n
- **Banda:** 2.4 GHz

```python
# Ejemplo de código de referencia
import network

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect('SSID', 'PASSWORD')

while not wlan.isconnected():
    pass

print('Conectado a WiFi')
print('IP:', wlan.ifconfig()[0])
```

### 5. Envío de Datos a Supabase

#### Endpoint
- **URL:** https://vgcvsjkjpvcydrutghvq.supabase.co
- **Path:** /rest/v1/sensor_readings
- **Método:** POST
- **Headers:**
  - Content-Type: application/json
  - Authorization: Bearer {SUPABASE_ANON_KEY}

#### Payload JSON
```json
{
    "gas_raw": 1234,
    "gas_percentage": 30.12,
    "gas_alert": false,
    "rain_raw": 567,
    "rain_percentage": 13.85,
    "rain_detected": false,
    "pot_raw": 2048,
    "pot_percentage": 50.00,
    "pot_angle": 135.00,
    "led_state": false,
    "buzzer_state": false,
    "device_id": "esp32_001"
}
```

```python
# Ejemplo de código de referencia
import urequests

url = 'https://vgcvsjkjpvcydrutghvq.supabase.co/rest/v1/sensor_readings'
headers = {
    'Content-Type': 'application/json',
    'Authorization': 'Bearer YOUR_ANON_KEY'
}
data = {
    'gas_raw': gas_value,
    'gas_percentage': gas_percentage,
    'gas_alert': gas_value > 500,
    'rain_raw': rain_value,
    'rain_percentage': rain_percentage,
    'rain_detected': rain_value < 2000,
    'pot_raw': pot_value,
    'pot_percentage': pot_percentage,
    'pot_angle': pot_angle,
    'led_state': False,
    'buzzer_state': False,
    'device_id': 'esp32_001'
}

response = urequests.post(url, json=data, headers=headers)
print('Respuesta:', response.status_code)
```

### 6. Manejo de Errores

#### Tipos de Errores
- **Error de conexión WiFi:** Reintentar conexión
- **Error de conexión a Supabase:** Reintentar envío
- **Error de lectura de sensores:** Usar valor por defecto
- **Error de memoria:** Reiniciar ESP32

```python
# Ejemplo de código de referencia
try:
    # Intentar conectar WiFi
    wlan.connect('SSID', 'PASSWORD')
except Exception as e:
    print('Error WiFi:', e)
    # Reintentar
```

### 7. Preparación de Servos (FASE 5)

#### Configuración PWM
- **Pines:** GPIO 21 (Servo 1), GPIO 4 (Servo 2)
- **Frecuencia:** 50 Hz
- **Resolución:** 16 bits (0-65535)

```python
# Ejemplo de código de referencia
from machine import PWM

servo1 = PWM(machine.Pin(21), freq=50)
servo2 = PWM(machine.Pin(4), freq=50)

# Función para mover servo
def set_servo_angle(servo, angle):
    duty = int((angle / 270) * 1023) + 26
    servo.duty(duty)
```

⚠️ **IMPORTANTE:** Los servos se mantienen desactivados hasta tener fuente externa de 5V mínimo 2A.

## Ciclo de Ejecución

### Loop Principal
```
1. Conectar WiFi
2. Leer sensores (MQ-2, Rain, Potenciómetro)
3. Convertir valores raw a porcentajes
4. Detectar alertas
5. Enviar datos a Supabase
6. Esperar 10 segundos
7. Repetir desde paso 2
```

### Intervalo de Lectura
- **Frecuencia:** Cada 10 segundos
- **Justificación:** Balance entre actualización en tiempo real y consumo de energía
- **Ajustable:** Modificar en config.py

## Archivos de Configuración

### config.example.py
```python
"""
Archivo de configuración de ejemplo para ESP32.
Copia este archivo a config.py y completa con tus credenciales reales.
"""

# Configuración WiFi
WIFI_SSID = "TU_WIFI_SSID"
WIFI_PASSWORD = "TU_WIFI_PASSWORD"

# Configuración Supabase
SUPABASE_URL = "https://tu-proyecto.supabase.co"
SUPABASE_KEY = "tu-anon-key"

# Configuración del dispositivo
DEVICE_ID = "esp32_001"

# Intervalo de lectura de sensores (en segundos)
SENSOR_READ_INTERVAL = 10

# Umbrales de alerta
GAS_ALERT_THRESHOLD = 500
POTENTIOMETER_ALERT_THRESHOLD = 3000
```

## Estado Actual del Script MicroPython

### FASE 1: ✅ Completada
- Lectura de MQ-2 funcionando
- Lectura de Rain Sensor funcionando
- Lectura de Potenciómetro funcionando
- Conexión WiFi funcionando
- Envío de datos a Supabase funcionando

### FASE 2: 🔄 En Progreso
- Dashboard Python desarrollado
- Base de datos Supabase configurada
- Frontend web con Tailwind CSS

### FASE 3: ⏳ Pendiente
- Control de LED (GPIO 22)
- Control de Buzzer (GPIO 27)

### FASE 4: ⏳ Pendiente
- Lectura de RFID RC522
- Autenticación de usuarios

### FASE 5: ⏳ Pendiente
- Control de Servos
- Fuente externa de 5V

## Seguridad Eléctrica

⚠️ **IMPORTANTE:** Ver `docs/riesgos_conexion.md` para detalles completos sobre riesgos eléctricos.

### Riesgos Críticos
- **Servos:** Requieren fuente externa de 5V mínimo 2A
- **MQ-2:** Si se alimenta a 5V, requiere divisor de voltaje en AO
- **RC522:** Debe alimentarse con 3.3V, NO con 5V

## Notas Importantes

1. **Código Final:** El código final de MicroPython que se cargará en Thonny se trabajará por separado
2. **Referencia:** El archivo `esp32/main_REFERENCIA.py` es solo para referencia y documentación
3. **Configuración:** Usar `esp32/config.example.py` como plantilla para `config.py`
4. **Seguridad:** No subir `config.py` con credenciales reales a repositorios públicos
5. **Servos:** Mantener servos desactivados hasta tener fuente externa

## Referencias

- [MicroPython Documentation](https://docs.micropython.org/)
- [ESP32 MicroPython Guide](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/micropython/index.html)
- [Supabase REST API](https://supabase.com/docs/guides/api)
