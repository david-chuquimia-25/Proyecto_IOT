# PREGUNTA 2: DISEÑO DE LA RED IOT

## Descripción General

El sistema IoT utiliza una arquitectura de red basada en WiFi para conectar el nodo ESP32 con una base de datos en la nube (Supabase), permitiendo el monitoreo en tiempo real a través de un dashboard web.

## Diagrama de la Red IoT

```
┌─────────────┐
│  Sensores   │
│  Físicos    │
└──────┬──────┘
       │ ADC/GPIO
       ▼
┌─────────────┐
│    ESP32    │
│  Nodo IoT   │
└──────┬──────┘
       │ WiFi
       ▼
┌─────────────┐
│  Router WiFi│
│  Internet   │
└──────┬──────┘
       │ HTTPS
       ▼
┌─────────────┐
│  Supabase   │
│  PostgreSQL │
│  + API REST │
└──────┬──────┘
       │ REST API
       ▼
┌─────────────┐
│  Dashboard  │
│   Python    │
│  Flask +    │
│  WebSocket  │
└──────┬──────┘
       │ HTTP
       ▼
┌─────────────┐
│   Usuario   │
│  Navegador  │
└─────────────┘
```

## Componentes de la Red

### 1. Sensores Físicos
- **Función:** Capturan datos físicos del ambiente
- **Sensores:**
  - MQ-2: Detecta concentración de gases
  - Rain Sensor: Detecta presencia de lluvia
  - Potenciómetro: Simula valores analógicos
- **Protocolo:** ADC (Conversión Analógico-Digital)
- **Frecuencia de lectura:** Cada 10 segundos
- **Resolución:** 12 bits (0-4095 valores)

### 2. ESP32 - Nodo IoT
- **Función:** Procesa datos de sensores y los envía a la nube
- **Características:**
  - Microcontrolador: Dual-core Xtensa LX6 a 240 MHz
  - Conectividad: WiFi 802.11 b/g/n (2.4 GHz)
  - Protocolos: HTTP, HTTPS, WebSocket
  - Memoria: 520 KB SRAM, 4 MB Flash
- **Rol:** Edge device - procesamiento local y transmisión de datos

### 3. Router WiFi
- **Función:** Proporciona conexión a internet
- **Protocolo:** IEEE 802.11 b/g/n (2.4 GHz)
- **Seguridad:** WPA2-PSK
- **Ancho de banda:** 20 MHz o 40 MHz
- **Rol:** Puente entre ESP32 e internet

### 4. Supabase/PostgreSQL
- **Función:** Almacena datos y expone API REST
- **Tecnologías:**
  - Base de datos: PostgreSQL 15
  - API: REST API automática
  - Realtime: WebSocket para actualizaciones en tiempo real
  - Auth: Sistema de autenticación
- **URL:** https://vgcvsjkjpvcydrutghvq.supabase.co
- **Rol:** Backend as a Service (BaaS)

### 5. Dashboard Python
- **Función:** Consulta y visualiza datos
- **Tecnologías:**
  - Framework: Flask
  - WebSocket: Flask-SocketIO
  - Gráficos: Chart.js
  - Estilos: Tailwind CSS
- **Puerto:** 8080
- **Rol:** Interfaz de usuario para monitoreo

### 6. Usuario
- **Función:** Monitorea el estado del sistema
- **Acceso:** Navegador web (Chrome, Firefox, Safari)
- **Autenticación:** Usuario/contraseña con hashing
- **Rol:** Operador del sistema

## Protocolos Utilizados

### 1. ADC (Analog-to-Digital Converter)
- **Descripción:** Conversión de señales analógicas a digitales
- **Uso:** Lectura de MQ-2, Rain Sensor, Potenciómetro
- **Resolución:** 12 bits (0-4095)
- **Pines:** GPIO 32, 33, 34 (ADC1_CH4, ADC1_CH5, ADC1_CH6)
- **Frecuencia de muestreo:** Hasta 2 MHz

### 2. GPIO (General Purpose Input/Output)
- **Descripción:** Control de entradas y salidas digitales
- **Uso:** Control de LED, Buzzer, Servos, RFID
- **Modos:** Input, Output, PWM
- **Niveles de voltaje:** 0V (LOW), 3.3V (HIGH)

### 3. WiFi (Wireless Fidelity)
- **Descripción:** Conexión inalámbrica a internet
- **Estándar:** IEEE 802.11 b/g/n
- **Banda:** 2.4 GHz
- **Seguridad:** WPA2-PSK
- **SSID:** AXS_2.4G_SXkUj6
- **Uso:** Comunicación ESP32 ↔ Router ↔ Supabase

### 4. HTTP POST
- **Descripción:** Envío de datos del ESP32 a Supabase
- **Método:** POST
- **Formato:** JSON
- **Headers:** 
  - Content-Type: application/json
  - Authorization: Bearer {SUPABASE_ANON_KEY}
- **Endpoint:** https://vgcvsjkjpvcydrutghvq.supabase.co/rest/v1/sensor_readings
- **Frecuencia:** Cada 10 segundos

### 5. REST API
- **Descripción:** Consulta de datos desde el dashboard
- **Métodos:** GET, POST, PUT, DELETE
- **Formato:** JSON
- **Endpoints:**
  - GET /sensor_readings - Obtener lecturas de sensores
  - GET /alerts - Obtener alertas
  - GET /access_logs - Obtener logs de acceso
- **Uso:** Dashboard Python ↔ Supabase

### 6. WebSocket
- **Descripción:** Comunicación bidireccional en tiempo real
- **Protocolo:** WebSocket (RFC 6455)
- **Librería:** Flask-SocketIO
- **Eventos:**
  - connect - Cliente conectado
  - disconnect - Cliente desconectado
  - new_sensor_data - Nuevo dato de sensor
  - data_update - Actualización de datos
- **Uso:** Dashboard ↔ Usuario (actualizaciones en tiempo real)

### 7. PWM (Pulse Width Modulation)
- **Descripción:** Control de servomotores
- **Frecuencia:** 50 Hz
- **Resolución:** 16 bits (0-65535)
- **Pines:** GPIO 21, GPIO 4
- **Uso:** Control de servos en fase final

### 8. SPI (Serial Peripheral Interface)
- **Descripción:** Comunicación con RFID RC522
- **Velocidad:** Hasta 10 MHz
- **Pines:**
  - MOSI: GPIO 23
  - MISO: GPIO 19
  - SCK: GPIO 18
  - SS/SDA: GPIO 5
  - RST: GPIO 21
- **Uso:** RFID RC522 en fase final

## Flujo de Datos

### Flujo de Lectura de Sensores
```
Sensores → ADC ESP32 → Procesamiento → HTTP POST → Supabase → Dashboard → Usuario
```

### Flujo de Alertas
```
Supabase Trigger → Tabla alerts → WebSocket → Dashboard → Usuario
```

### Flujo de Control de Actuadores
```
Dashboard → WebSocket → ESP32 → GPIO → LED/Buzzer/Servos
```

## Seguridad de la Red

### 1. WiFi
- **Encriptación:** WPA2-PSK (AES)
- **Contraseña:** 552wjcUK
- **Oculto:** No
- **MAC Filtering:** No configurado

### 2. Supabase
- **Autenticación:** JWT (JSON Web Token)
- **Row Level Security (RLS):** Habilitado
- **API Keys:**
  - Anon Key: Pública para lectura
  - Service Key: Privada para operaciones administrativas
- **HTTPS:** Sí (TLS 1.3)

### 3. Dashboard
- **Autenticación:** Usuario/contraseña
- **Hashing:** werkzeug.security (PBKDF2)
- **Sesión:** Flask session con secret key
- **CORS:** Configurado para permitir conexiones

### 4. Datos en Tránsito
- **Encriptación:** TLS 1.3
- **Protocolo:** HTTPS
- **Certificado:** SSL/TLS de Supabase

## Latencia y Rendimiento

### Tiempos de Respuesta
- **Lectura de sensores:** < 1 ms
- **Procesamiento ESP32:** < 10 ms
- **HTTP POST a Supabase:** 100-500 ms (depende de red)
- **WebSocket:** < 50 ms
- **Dashboard actualización:** < 100 ms

### Frecuencia de Actualización
- **Sensores:** Cada 10 segundos
- **Dashboard:** Cada 3-5 segundos (polling) o en tiempo real (WebSocket)
- **Alertas:** Inmediato (trigger de base de datos)

## Escalabilidad

### Capacidad Actual
- **Sensores:** 3 sensores analógicos
- **Dispositivos:** 1 ESP32
- **Usuarios:** Ilimitado (limitado por Supabase plan)
- **Datos:** Almacenamiento ilimitado (limitado por Supabase plan)

### Escalabilidad Futura
- **Más ESP32:** Agregar más dispositivos con device_id único
- **Más sensores:** Agregar hasta 18 pines ADC
- **Más usuarios:** Escalar plan de Supabase
- **Más datos:** Escalar plan de Supabase

## Diagrama de Secuencia

### Secuencia de Lectura de Sensores
```
ESP32                  Supabase              Dashboard
  │                        │                     │
  │── Leer sensores ──────>│                     │
  │                        │                     │
  │── HTTP POST ──────────>│                     │
  │                        │── Trigger ────────>│
  │                        │                     │
  │                        │── WebSocket ──────>│
  │                        │                     │
  │                        │<── ACK ───────────│
  │<── ACK ────────────────│                     │
```

## Referencias

- [ESP32 WiFi Documentation](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/network/esp_wifi.html)
- [Supabase Documentation](https://supabase.com/docs)
- [WebSocket RFC 6455](https://tools.ietf.org/html/rfc6455)
- [REST API Best Practices](https://restfulapi.net/)
