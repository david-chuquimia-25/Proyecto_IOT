# 🌐 Sistema IoT de Monitoreo con ESP32

Sistema IoT completo con ESP32, Supabase y Python para monitoreo de sensores en tiempo real y control de acceso, diseñado para evaluación académica.

## 📋 Descripción del Proyecto

Este proyecto implementa un sistema IoT que captura datos de sensores físicos (MQ-2, Rain Sensor, Potenciómetro) mediante un ESP32, los envía a una base de datos en la nube (Supabase/PostgreSQL), y los visualiza en un dashboard web con actualización en tiempo real.

### Objetivo

Desarrollar un sistema IoT defendible y coherente con la rúbrica de evaluación, enfocado en:

- Diseño de circuito del nodo IoT
- Diseño de la red IoT
- Diseño de base de datos
- Diseño del frontend
- Desarrollo del script en MicroPython
- Dashboard en Python

## 🏗️ Arquitectura del Sistema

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

## 📁 Estructura del Proyecto

```
Proyecto_IOT/
├── esp32/
│   ├── main_REFERENCIA.py        # Código de referencia MicroPython
│   ├── config.example.py         # Plantilla de configuración
│   └── README_ESP32.md           # Documentación ESP32
├── dashboard/
│   ├── app.py                    # Aplicación Flask principal
│   ├── config.py                 # Configuración centralizada
│   ├── requirements.txt          # Dependencias Python
│   ├── templates/                # Plantillas HTML
│   │   ├── login_simple.html     # Página de login
│   │   └── dashboard_fixed_continuous.html  # Dashboard principal
│   └── static/                   # Archivos estáticos
│       ├── css/                  # Hojas de estilo
│       └── js/                   # Scripts JavaScript
├── database/
│   └── schema.sql                # Esquema de base de datos
├── docs/
│   ├── PREGUNTA_1_CIRCUITO.md    # Diseño del circuito
│   ├── PREGUNTA_2_RED_IOT.md     # Diseño de la red IoT
│   ├── PREGUNTA_3_BASE_DATOS.md  # Diseño de base de datos
│   ├── PREGUNTA_4_FRONTEND.md    # Diseño del frontend
│   ├── PREGUNTA_5_MICROPYTHON.md # Desarrollo MicroPython
│   ├── PREGUNTA_6_DASHBOARD.md   # Dashboard en Python
│   ├── riesgos_conexion.md       # Riesgos eléctricos
│   └── tabla_conexiones.md       # Tabla de conexiones
├── assets/                       # Imágenes y recursos
├── .env.example                  # Plantilla de variables de entorno
└── README.md                     # Este archivo
```

## 🔌 Componentes de Hardware

### FASE 1: Sensores Básicos (Conectados Físicamente)

1. **Sensor de Gas MQ-2** - GPIO 32
   - Rango: 200-10000 ppm
   - Voltaje: 5V (con divisor de voltaje en AO)
   - Umbral de alerta: > 500 (raw)

2. **Sensor de Lluvia Rain Sensor** - GPIO 33
   - Voltaje: 3.3V
   - Detección: < 2000 (raw) = lluvia
   - Salida: Analógica

3. **Potenciómetro** - GPIO 34
   - Valor: 10 kΩ
   - Voltaje: 3.3V
   - Uso: Simulación de sensores

### FASE 3: Actuadores Simples (Pendiente)

4. **LED** - GPIO 22
   - Resistencia: 220Ω o 330Ω
   - Indicación visual

5. **Buzzer** - GPIO 27
   - Resistencia opcional: 100Ω
   - Alertas sonoras

### FASE 4: RFID (Pendiente)

6. **RFID RC522**
   - Voltaje: 3.3V (CRÍTICO: NO 5V)
   - Comunicación: SPI
   - Pines: SDA, SCK, MOSI, MISO, RST

### FASE 5: Servos (Pendiente)

7. **Servomotores**
   - GPIO 21 (Servo 1), GPIO 4 (Servo 2)
   - Fuente externa: 5V mínimo 2A
   - Requiere GND común

## 🚀 Configuración Rápida

### 1. Configuración de Base de Datos

1. Crear un proyecto en Supabase
2. Ejecutar el esquema SQL:
   ```bash
   # Copiar y pegar el contenido de database/schema.sql
   # en el SQL Editor de Supabase
   ```

3. Obtener credenciales:
   - Project URL: `https://tu-proyecto.supabase.co`
   - Anon Key: `tu-anon-key`

### 2. Configuración de Variables de Entorno

```bash
# Copiar el archivo de ejemplo
cp .env.example .env

# Editar .env con tus credenciales reales
nano .env
```

### 3. Ejecutar el Dashboard

```bash
# Instalar dependencias
cd dashboard
pip install -r requirements.txt

# Ejecutar la aplicación
python app.py
```

El dashboard estará disponible en: `http://localhost:8080`

### 4. Configuración del ESP32

⚠️ **IMPORTANTE:** El código final de MicroPython se trabajará por separado en Thonny. El archivo `esp32/main_REFERENCIA.py` es solo de referencia.

1. Instalar MicroPython en el ESP32
2. Copiar `esp32/config.example.py` a `config.py`
3. Completar con credenciales reales
4. Cargar el script en Thonny

## 🔒 Seguridad

### Variables de Entorno
- **NO exponer claves reales** en el código
- Usar `.env` para credenciales
- Incluir `.env` en `.gitignore`
- Usar `.env.example` como plantilla

### Seguridad Eléctrica
⚠️ Ver `docs/riesgos_conexion.md` para detalles completos

- **MQ-2:** Usar divisor de voltaje si se alimenta a 5V
- **RC522:** Alimentar obligatoriamente con 3.3V
- **Servos:** Usar fuente externa de 5V mínimo 2A
- **LED:** Usar resistencia de 220Ω o 330Ω
- **GND común:** Todos los GND deben estar conectados

## 📊 Estado Actual del Hardware

### FASE 1: ✅ Completada
- MQ-2 conectado a GPIO 32
- Rain Sensor conectado a GPIO 33
- Potenciómetro conectado a GPIO 34
- Lectura de sensores funcionando
- Envío de datos a Supabase funcionando

### FASE 2: 🔄 En Progreso
- Dashboard Python desarrollado
- Base de datos Supabase configurada
- Frontend web con Tailwind CSS
- WebSocket para actualización en tiempo real

### FASE 3: ⏳ Pendiente
- LED (GPIO 22) - por conectar
- Buzzer (GPIO 27) - por conectar

### FASE 4: ⏳ Pendiente
- RFID RC522 - por conectar
- Sistema de autenticación RFID

### FASE 5: ⏳ Pendiente
- Servos con fuente externa
- GPIO 21 y GPIO 4
- Control mecánico

## 📚 Documentación por Preguntas

### PREGUNTA 1: Diseño del Circuito del Nodo IoT
Ver: `docs/PREGUNTA_1_CIRCUITO.md`

- Imagen del circuito de referencia
- Tabla de componentes
- Tabla de conexiones
- Explicación de sensores y actuadores
- Riesgos de conexión
- Explicación de fases

### PREGUNTA 2: Diseño de la Red IoT
Ver: `docs/PREGUNTA_2_RED_IOT.md`

- Diagrama de red
- Roles de componentes
- Protocolos (ADC, GPIO, WiFi, HTTP, REST, PWM, SPI)
- Flujo de datos
- Seguridad de la red

### PREGUNTA 3: Diseño de Base de Datos
Ver: `docs/PREGUNTA_3_BASE_DATOS.md`

- Estructura de tablas
- Campos y tipos de datos
- Índices para optimización
- Row Level Security (RLS)
- Triggers automáticos
- Consultas típicas

### PREGUNTA 4: Diseño del Frontend
Ver: `docs/PREGUNTA_4_FRONTEND.md`

- Tecnologías utilizadas (Flask, Tailwind CSS, Chart.js)
- Estructura del frontend
- Páginas (login, dashboard)
- Seguridad del frontend
- Diseño responsive

### PREGUNTA 5: Desarrollo del Script en MicroPython
Ver: `docs/PREGUNTA_5_MICROPYTHON.md`

⚠️ NO modificar el código final de Thonny

- Funcionalidades del script
- Lectura de sensores
- Conversión de valores
- Detección de alertas
- Conexión WiFi
- Envío de datos a Supabase

### PREGUNTA 6: Dashboard en Python
Ver: `docs/PREGUNTA_6_DASHBOARD.md`

- Funcionalidad del dashboard
- Actualización en tiempo real
- Métricas utilizadas
- Gráficos
- Tabla de datos
- Alertas

## 🔧 Usuarios de Demostración

El dashboard incluye usuarios de prueba:

- **admin / admin123** (Administrador)
- **user / user123** (Usuario)
- **demo / demo123** (Invitado)

⚠️ Cambiar estas contraseñas en producción.

## 🛠️ Tecnologías Utilizadas

### Hardware
- ESP32 DevKit V1
- Sensor de Gas MQ-2
- Sensor de Lluvia Rain Sensor
- Potenciómetro 10 kΩ
- LED
- Buzzer
- RFID RC522 (fase 4)
- Servomotores (fase 5)

### Software
- **MicroPython:** Para el ESP32
- **Flask:** Framework web para el dashboard
- **Flask-SocketIO:** WebSocket para actualización en tiempo real
- **Supabase:** Base de datos PostgreSQL en la nube
- **Tailwind CSS:** Framework de diseño CSS
- **Chart.js:** Visualización de datos en gráficos
- **Werkzeug Security:** Hashing de contraseñas

## 🚨 Riesgos Eléctricos

⚠️ Ver `docs/riesgos_conexion.md` para detalles completos

1. **GPIO Analógicos:** El ESP32 trabaja con 3.3V. Si un sensor entrega 5V, puede dañarlo.
2. **Servos:** Requieren fuente externa de 5V mínimo 2A. No alimentar desde el ESP32.
3. **RFID RC522:** Debe alimentarse con 3.3V, NO con 5V.
4. **LED:** Usar resistencia de 220Ω o 330Ω.
5. **GND Común:** Todos los GND deben estar conectados entre sí.

## 📖 Referencias

- [ESP32 Datasheet](https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf)
- [MQ-2 Datasheet](https://www.sparkfun.com/datasheets/Sensors/MQ-2.pdf)
- [RC522 Datasheet](https://www.nxp.com/docs/en/data-sheet/MFRC522.pdf)
- [Supabase Documentation](https://supabase.com/docs)
- [Flask Documentation](https://flask.palletsprojects.com/)

## 📄 Licencia

Este proyecto es de código abierto y está disponible bajo la Licencia MIT.

## 🆘 Troubleshooting

### Problemas Comunes

- **WiFi Connection:** Verificar credenciales y fuerza de señal
- **Database Errors:** Verificar URL y API keys
- **Sensor Readings:** Verificar cableado y alimentación
- **Dashboard Not Loading:** Asegurar que las dependencias estén instaladas

### Soporte

- Ver la documentación en `docs/`
- Revisar el esquema de base de datos en `database/schema.sql`
- Verificar riesgos eléctricos en `docs/riesgos_conexion.md`
- Consultar tabla de conexiones en `docs/tabla_conexiones.md`

---

**Desarrollado para evaluación académica con ESP32, Supabase, Flask y Tailwind CSS**
