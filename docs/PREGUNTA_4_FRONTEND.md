# PREGUNTA 4: DISEÑO DEL FRONTEND

## Descripción General

El Frontend del proyecto IoT está implementado con Flask como framework web, utilizando Tailwind CSS para el diseño visual, Chart.js para la visualización de datos en tiempo real, y Flask-SocketIO para la comunicación bidireccional mediante WebSocket.

## Estructura del Frontend

### Ubicación de Archivos

```
dashboard/
├── app.py                    # Aplicación Flask principal
├── config.py                 # Configuración centralizada
├── requirements.txt          # Dependencias Python
├── templates/                # Plantillas HTML
│   ├── login_simple.html     # Página de login
│   └── dashboard_fixed_continuous.html  # Dashboard principal
└── static/                   # Archivos estáticos
    ├── css/                  # Hojas de estilo (usa Tailwind CDN)
    └── js/                   # Scripts JavaScript ( usa CDN)
```

## Tecnologías Utilizadas

### 1. Flask
- **Versión:** 3.0.0
- **Propósito:** Framework web para el backend
- **Características:**
  - Routing de URLs
  - Renderizado de plantillas
  - Manejo de sesiones
  - Flash messages para notificaciones
  - Integración con SocketIO

### 2. Flask-SocketIO
- **Versión:** 5.3.6
- **Propósito:** Comunicación bidireccional en tiempo real
- **Características:**
  - WebSocket para actualizaciones en tiempo real
  - Eventos: connect, disconnect, new_sensor_data, data_update
  - Soporte para múltiples clientes conectados

### 3. Tailwind CSS
- **Versión:** CDN (última versión)
- **Propósito:** Framework de diseño CSS
- **Características:**
  - Clases utilitarias para diseño responsive
  - Diseño moderno y profesional
  - Gradientes, sombras, animaciones
  - Compatible con todos los navegadores modernos

### 4. Chart.js
- **Versión:** CDN (última versión)
- **Propósito:** Visualización de datos en gráficos
- **Características:**
  - Gráficos de líneas para datos históricos
  - Actualización en tiempo real
  - Responsive y animado
  - Colores personalizados

### 5. Supabase Python Client
- **Versión:** 2.3.4
- **Propósito:** Cliente Python para Supabase
- **Características:**
  - Consultas a la base de datos
  - Autenticación
  - Realtime subscriptions

### 6. Werkzeug Security
- **Versión:** 3.0.1
- **Propósito:** Hashing de contraseñas
- **Características:**
  - generate_password_hash: Para crear hashes
  - check_password_hash: Para verificar contraseñas
  - Algoritmo PBKDF2 con SHA-256

## Páginas del Frontend

### 1. Página de Login (login_simple.html)

#### Ubicación
```
dashboard/templates/login_simple.html
```

#### Características
- **Diseño:** Profesional con gradientes oscuros (slate/blue/indigo)
- **Glass effect:** Backdrop-filter blur para efecto moderno
- **Iconos SVG:** Iconos profesionales en lugar de emojis
- **Fuente:** Inter para tipografía moderna
- **Validación:** Validación del lado del cliente con JavaScript
- **Feedback visual:** Bordes rojos y mensajes de error en tiempo real

#### Campos del Formulario
- **Usuario:** Mínimo 3 caracteres
- **Contraseña:** Mínimo 4 caracteres
- **Hashing:** Contraseñas hasheadas con werkzeug.security

#### Usuarios de Demostración
- admin / admin123 (Administrador)
- user / user123 (Usuario)
- demo / demo123 (Invitado)

#### Código de Validación JavaScript
```javascript
document.getElementById('loginForm').addEventListener('submit', function(e) {
    const username = document.getElementById('username');
    const password = document.getElementById('password');
    const usernameError = document.getElementById('usernameError');
    const passwordError = document.getElementById('passwordError');
    let isValid = true;

    // Validar usuario
    if (username.value.length < 3) {
        usernameError.classList.remove('hidden');
        username.classList.add('border-red-500', 'bg-red-50');
        isValid = false;
    } else {
        usernameError.classList.add('hidden');
        username.classList.remove('border-red-500', 'bg-red-50');
    }

    // Validar contraseña
    if (password.value.length < 4) {
        passwordError.classList.remove('hidden');
        password.classList.add('border-red-500', 'bg-red-50');
        isValid = false;
    } else {
        passwordError.classList.add('hidden');
        password.classList.remove('border-red-500', 'bg-red-50');
    }

    if (!isValid) {
        e.preventDefault();
    }
});
```

### 2. Dashboard Principal (dashboard_fixed_continuous.html)

#### Ubicación
```
dashboard/templates/dashboard_fixed_continuous.html
```

#### Características
- **Diseño:** Profesional con Tailwind CSS
- **Header:** Glass effect con logo, estado de conexión, usuario, logout
- **Grid responsive:** Se adapta a diferentes tamaños de pantalla
- **Actualización en tiempo real:** WebSocket para datos en vivo
- **Gráficos:** Chart.js para visualización histórica

#### Secciones del Dashboard

##### 1. Tarjetas de Estadísticas (4 tarjetas)
- **Lecturas de Sensores:** Número total de lecturas
- **Alertas Activas:** Número de alertas activas
- **Clientes Conectados:** Número de usuarios conectados
- **Última Actualización:** Timestamp de la última actualización

##### 2. Gráficos (2 gráficos)
- **Sensor de Gas:** Gráfico de línea con datos históricos
- **Potenciómetro:** Gráfico de línea con datos históricos
- **Badge "EN VIVO":** Indicador de actualización en tiempo real

##### 3. Secciones de Datos (2 secciones)
- **Datos de Sensores Recientes:** Lista de las últimas 10 lecturas
- **Alertas:** Lista de alertas activas

#### Código de WebSocket JavaScript
```javascript
const socket = io();

socket.on('connect', () => {
    console.log('Conectado al servidor');
    document.getElementById('connectionStatus').classList.remove('bg-red-500');
    document.getElementById('connectionStatus').classList.add('bg-green-500');
    document.getElementById('connectionStatus').textContent = 'Conectado';
});

socket.on('new_sensor_data', (sensor) => {
    console.log('Nuevo dato de sensor:', sensor);
    updateCharts(sensor);
    updateSensorList([sensor]);
});

socket.on('data_update', (data) => {
    console.log('Actualización de datos:', data);
    if (data.sensors && data.sensors.length > 0) {
        updateCharts(data.sensors[0]);
        updateSensorList(data.sensors);
    }
    updateStats(data);
});
```

## Colores y Estados

### Estados Normales
- **Gas:** Azul (normal), Naranja (alerta)
- **Lluvia:** Verde (sin lluvia), Amarillo (lluvia detectada)
- **Potenciómetro:** Azul (normal), Naranja (alto)
- **Conexión:** Verde (conectado), Rojo (desconectado)

### Estados de Alerta
- **Gas > 500:** Alerta alta (rojo)
- **Lluvia detectada:** Alerta media (amarillo)
- **Potenciómetro > 3000:** Alerta media (amarillo)

## Seguridad del Frontend

### 1. Variables de Entorno
- **Archivo:** .env (no incluido en el repositorio)
- **Archivo de ejemplo:** .env.example
- **Claves:** Supabase URL y Anon Key
- **No exponer claves reales en el frontend**

### 2. Autenticación
- **Sesiones:** Flask session con secret key
- **Hashing:** Contraseñas hasheadas con werkzeug.security
- **Protección de rutas:** @login_required para rutas protegidas

### 3. Validación
- **Lado del cliente:** JavaScript para validación inmediata
- **Lado del servidor:** Validación en Flask antes de procesar

## Organización del Código

### Separación de Responsabilidades

#### HTML (templates/)
- Estructura semántica
- Clases de Tailwind CSS
- Mínimo JavaScript inline

#### CSS (static/css/)
- Actualmente vacío (usa Tailwind CDN)
- Futuro: Estilos personalizados si es necesario

#### JavaScript (static/js/)
- Actualmente vacío (usa CDN)
- Futuro: Scripts personalizados si es necesario

#### Python (app.py)
- Lógica de negocio
- Rutas y endpoints
- Manejo de WebSocket
- Conexión a Supabase

## Integración con Backend

### 1. API REST
- **Endpoint:** /api/data
- **Método:** GET
- **Respuesta:** JSON con datos de sensores
- **Uso:** Consulta de datos históricos

### 2. WebSocket
- **Eventos:**
  - connect: Cliente conectado
  - disconnect: Cliente desconectado
  - new_sensor_data: Nuevo dato de sensor
  - data_update: Actualización de datos
  - stats_update: Actualización de estadísticas

### 3. Supabase
- **Cliente Python:** supabase-py
- **Consultas:** SELECT, INSERT
- **Realtime:** WebSocket para actualizaciones

## Diseño Responsive

### Breakpoints de Tailwind
- **sm:** 640px (tablets pequeñas)
- **md:** 768px (tablets)
- **lg:** 1024px (laptops)
- **xl:** 1280px (desktops)

### Grid Layouts
- **Stats Grid:** 1 columna (móvil), 2 columnas (tablet), 4 columnas (desktop)
- **Charts Grid:** 1 columna (móvil), 2 columnas (tablet+)
- **Data Grid:** 1 columna (móvil), 2 columnas (tablet+)

## Accesibilidad

### Características
- **Contraste:** Cumple con WCAG AA
- **Etiquetas:** Labels para todos los inputs
- **Focus:** Estados de focus visibles
- **Iconos:** Iconos SVG con aria-labels
- **Color:** No dependencia exclusiva del color

## Rendimiento

### Optimizaciones
- **CDN:** Tailwind CSS y Chart.js desde CDN
- **Lazy Loading:** Carga diferida de gráficos
- **WebSocket:** Actualizaciones eficientes sin polling excesivo
- **Caching:** Cache de navegador para assets estáticos

## Referencias

- [Flask Documentation](https://flask.palletsprojects.com/)
- [Tailwind CSS Documentation](https://tailwindcss.com/docs)
- [Chart.js Documentation](https://www.chartjs.org/docs/)
- [Flask-SocketIO Documentation](https://flask-socketio.readthedocs.io/)
