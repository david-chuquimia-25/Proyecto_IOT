# PREGUNTA 3: DISEÑO DE BASE DE DATOS

## Descripción General

La base de datos está implementada en PostgreSQL a través de Supabase, un servicio de Backend as a Service (BaaS) que proporciona base de datos, API REST, autenticación y WebSocket en tiempo real.

## Ubicación del Schema

El archivo SQL se encuentra en:
```
database/schema.sql
```

## Tablas de la Base de Datos

### 1. Tabla Principal: sensor_readings

Esta tabla almacena todas las lecturas de sensores enviadas por el ESP32.

#### Estructura

| Campo | Tipo | Descripción | Justificación |
|-------|------|-------------|---------------|
| id | BIGSERIAL | Identificador único autoincremental | Clave primaria para identificar cada registro |
| device_id | VARCHAR(50) | Identificador del dispositivo (ej: 'esp32_001') | Permite múltiples dispositivos en el futuro |
| gas_raw | INTEGER | Valor raw del sensor MQ-2 (0-4095) | Valor crudo del ADC para análisis |
| gas_percentage | NUMERIC(5,2) | Porcentaje de gas (0-100) | Valor normalizado para visualización |
| gas_alert | BOOLEAN | Alerta de gas activada | Indica si se superó el umbral de alerta |
| rain_raw | INTEGER | Valor raw del sensor de lluvia (0-4095) | Valor crudo del ADC para análisis |
| rain_percentage | NUMERIC(5,2) | Porcentaje de humedad (0-100) | Valor normalizado para visualización |
| rain_detected | BOOLEAN | Lluvia detectada | Indica si se detectó lluvia |
| pot_raw | INTEGER | Valor raw del potenciómetro (0-4095) | Valor crudo del ADC para análisis |
| pot_percentage | NUMERIC(5,2) | Porcentaje del potenciómetro (0-100) | Valor normalizado para visualización |
| pot_angle | NUMERIC(5,2) | Ángulo aproximado (0-270°) | Valor para control de servos |
| led_state | BOOLEAN | Estado del LED (encendido/apagado) | Estado del actuador LED |
| buzzer_state | BOOLEAN | Estado del buzzer (encendido/apagado) | Estado del actuador buzzer |
| created_at | TIMESTAMPTZ | Timestamp de la lectura | Permite análisis temporal y ordenamiento |

#### Justificación de Campos

- **gas_raw y gas_percentage:** Almacenar ambos valores permite análisis técnicos (raw) y visualización intuitiva (percentage)
- **gas_alert:** Campo booleano para consultas rápidas de alertas sin necesidad de calcular en tiempo real
- **rain_detected:** Campo booleano para fácil filtrado de eventos de lluvia
- **pot_angle:** Preparado para fase 5 (servos), permite conversión directa a ángulo
- **led_state y buzzer_state:** Permiten rastreo del estado de actuadores para análisis de comportamiento
- **created_at:** Esencial para análisis temporal, gráficos históricos y detección de tendencias

### 2. Tabla de Alertas: alerts

Esta tabla almacena las alertas generadas automáticamente por triggers de la base de datos.

#### Estructura

| Campo | Tipo | Descripción | Justificación |
|-------|------|-------------|---------------|
| id | BIGSERIAL | Identificador único autoincremental | Clave primaria para identificar cada alerta |
| device_id | VARCHAR(50) | Identificador del dispositivo | Permite filtrar alertas por dispositivo |
| alert_type | VARCHAR(50) | Tipo de alerta (gas_alert, rain_alert, etc.) | Clasificación de alertas para filtrado |
| message | TEXT | Mensaje descriptivo de la alerta | Información detallada para el usuario |
| severity | VARCHAR(20) | Severidad (low, medium, high) | Priorización de alertas |
| created_at | TIMESTAMPTZ | Timestamp de la alerta | Permite análisis temporal y ordenamiento |

#### Justificación de Campos

- **alert_type:** Permite filtrar alertas por tipo (gas, lluvia, etc.)
- **severity:** Permite priorizar alertas críticas
- **message:** Proporciona contexto adicional para el usuario
- **created_at:** Permite análisis de frecuencia y patrones de alertas

### 3. Tabla de Usuarios RFID: users (FASE 4)

Esta tabla almacena los usuarios autorizados para acceso mediante RFID.

#### Estructura

| Campo | Tipo | Descripción | Justificación |
|-------|------|-------------|---------------|
| id | UUID | Identificador único | Clave primaria UUID para seguridad |
| email | VARCHAR(255) | Email del usuario | Identificación del usuario |
| rfid_uid | VARCHAR(50) | UID del tag RFID | Código único del tag RFID |
| created_at | TIMESTAMP WITH TIME ZONE | Fecha de creación | Auditoría de usuarios |
| updated_at | TIMESTAMP WITH TIME ZONE | Fecha de actualización | Auditoría de cambios |

#### Justificación de Campos

- **rfid_uid:** Código único del tag RFID para autenticación
- **email:** Identificación humana del usuario
- **UUID:** Más seguro que IDs secuenciales para autenticación

### 4. Tabla de Logs de Acceso: access_logs (FASE 4)

Esta tabla almacena los registros de acceso mediante RFID.

#### Estructura

| Campo | Tipo | Descripción | Justificación |
|-------|------|-------------|---------------|
| id | UUID | Identificador único | Clave primaria UUID |
| user_id | UUID (FK) | ID del usuario (referencia a users) | Relación con tabla users |
| rfid_uid | VARCHAR(20) | UID del tag RFID escaneado | Registro del tag escaneado |
| access_granted | BOOLEAN | Acceso concedido/denegado | Resultado del intento de acceso |
| timestamp | TIMESTAMP WITH TIME ZONE | Timestamp del acceso | Análisis temporal de accesos |
| device_id | VARCHAR(50) | Identificador del dispositivo | Permite filtrar por dispositivo |

#### Justificación de Campos

- **user_id:** Relación con tabla users para auditoría
- **access_granted:** Permite análisis de accesos denegados
- **timestamp:** Permite análisis de patrones de acceso

## Índices para Optimización

### Índices Creados

```sql
CREATE INDEX idx_sensor_readings_created_at ON sensor_readings(created_at DESC);
CREATE INDEX idx_sensor_readings_device_id ON sensor_readings(device_id);
CREATE INDEX idx_alerts_created_at ON alerts(created_at DESC);
CREATE INDEX idx_alerts_type ON alerts(alert_type);
CREATE INDEX idx_users_rfid ON users(rfid_uid);
CREATE INDEX idx_access_logs_timestamp ON access_logs(timestamp DESC);
CREATE INDEX idx_access_logs_user ON access_logs(user_id);
```

### Justificación de Índices

- **idx_sensor_readings_created_at:** Permite consultas rápidas de lecturas recientes (ORDER BY created_at DESC)
- **idx_sensor_readings_device_id:** Permite filtrar por dispositivo en sistemas multi-dispositivo
- **idx_alerts_created_at:** Permite consultas rápidas de alertas recientes
- **idx_alerts_type:** Permite filtrar alertas por tipo (gas, lluvia, etc.)
- **idx_users_rfid:** Permite búsqueda rápida de usuarios por RFID
- **idx_access_logs_timestamp:** Permite análisis temporal de accesos
- **idx_access_logs_user:** Permite filtrar logs por usuario

## Row Level Security (RLS)

### Políticas de Seguridad

#### sensor_readings
```sql
CREATE POLICY "Allow sensor data insertion" ON sensor_readings FOR INSERT WITH CHECK (true);
CREATE POLICY "Allow sensor data reading" ON sensor_readings FOR SELECT USING (true);
```
- **Justificación:** Permite que el ESP32 inserte datos sin autenticación (dispositivo IoT) y que el dashboard lea datos sin restricciones.

#### alerts
```sql
CREATE POLICY "Allow alert insertion" ON alerts FOR INSERT WITH CHECK (true);
CREATE POLICY "Allow alert reading" ON alerts FOR SELECT USING (true);
```
- **Justificación:** Permite que triggers inserten alertas automáticamente y que el dashboard lea alertas.

#### users
```sql
CREATE POLICY "Users can view own data" ON users FOR SELECT USING (auth.uid() = id);
CREATE POLICY "Users can update own data" ON users FOR UPDATE USING (auth.uid() = id);
```
- **Justificación:** Los usuarios solo pueden ver y modificar sus propios datos.

#### access_logs
```sql
CREATE POLICY "Allow access log insertion" ON access_logs FOR INSERT WITH CHECK (true);
CREATE POLICY "Allow access log reading" ON access_logs FOR SELECT USING (true);
```
- **Justificación:** Permite que el ESP32 inserte logs de acceso y que el dashboard lea logs.

## Triggers Automáticos

### Trigger de Alerta de Gas

```sql
CREATE OR REPLACE FUNCTION create_gas_alert()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.gas_value > 500 THEN
        INSERT INTO alerts (alert_type, message, severity)
        VALUES ('gas_alert', 'High gas concentration detected: ' || NEW.gas_value, 'high');
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER gas_alert_trigger
    AFTER INSERT ON sensor_readings
    FOR EACH ROW
    EXECUTE FUNCTION create_gas_alert();
```

- **Función:** Detecta concentración de gas > 500 y crea alerta automáticamente
- **Justificación:** Alerta inmediata sin necesidad de procesamiento en el ESP32

### Trigger de Alerta de Lluvia

```sql
CREATE OR REPLACE FUNCTION create_rain_alert()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.rain_detected = true THEN
        INSERT INTO alerts (alert_type, message, severity)
        VALUES ('rain_alert', 'Rain detected - take precautions', 'medium');
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER rain_alert_trigger
    AFTER INSERT ON sensor_readings
    FOR EACH ROW
    EXECUTE FUNCTION create_rain_alert();
```

- **Función:** Detecta lluvia y crea alerta automáticamente
- **Justificación:** Alerta inmediata sin necesidad de procesamiento en el ESP32

## Relaciones Entre Tablas

### Diagrama ER Simplificado

```
┌─────────────────┐
│  sensor_readings│
│  - id (PK)      │
│  - device_id    │
│  - gas_raw      │
│  - rain_raw     │
│  - pot_raw      │
│  - led_state    │
│  - buzzer_state │
│  - created_at   │
└─────────────────┘
         │
         │ (device_id)
         │
┌─────────────────┐
│     alerts      │
│  - id (PK)      │
│  - device_id    │
│  - alert_type   │
│  - message      │
│  - severity     │
│  - created_at   │
└─────────────────┘

┌─────────────────┐       ┌─────────────────┐
│     users       │◄──────│  access_logs    │
│  - id (PK)      │       │  - id (PK)      │
│  - email        │       │  - user_id (FK) │
│  - rfid_uid     │       │  - rfid_uid     │
│  - created_at   │       │  - access_granted│
│  - updated_at   │       │  - timestamp     │
└─────────────────┘       └─────────────────┘
```

## Uso para Análisis y Reportes

### Consultas Típicas

#### Últimas 20 lecturas de sensores
```sql
SELECT * FROM sensor_readings
ORDER BY created_at DESC
LIMIT 20;
```

#### Alertas de las últimas 24 horas
```sql
SELECT * FROM alerts
WHERE created_at > NOW() - INTERVAL '24 hours'
ORDER BY created_at DESC;
```

#### Promedio de gas por hora
```sql
SELECT 
    DATE_TRUNC('hour', created_at) as hour,
    AVG(gas_percentage) as avg_gas
FROM sensor_readings
WHERE created_at > NOW() - INTERVAL '24 hours'
GROUP BY hour
ORDER BY hour;
```

#### Logs de acceso por usuario
```sql
SELECT 
    u.email,
    COUNT(*) as access_count,
    SUM(CASE WHEN access_granted THEN 1 ELSE 0 END) as granted_count
FROM access_logs al
JOIN users u ON al.user_id = u.id
GROUP BY u.email;
```

## Optimización de Rendimiento

### Estrategias

1. **Índices en columnas frecuentemente consultadas:** created_at, device_id, alert_type
2. **Partitioning (futuro):** Particionar sensor_readings por fecha para manejar grandes volúmenes
3. **Connection Pooling:** Supabase maneja automáticamente el pool de conexiones
4. **Caching:** Supabase cachea consultas frecuentes automáticamente

### Escalabilidad

- **Lecturas:** Escalable horizontalmente a través de réplicas de lectura
- **Escrituras:** Escalable verticalmente aumentando recursos de Supabase
- **Almacenamiento:** Escalable aumentando el plan de Supabase

## Seguridad

### 1. Autenticación
- **Anon Key:** Para operaciones públicas (lectura de sensores)
- **Service Key:** Para operaciones administrativas (no expuesta en frontend)

### 2. Row Level Security (RLS)
- Políticas definidas para cada tabla
- Los usuarios solo pueden acceder a sus propios datos
- Los dispositivos IoT pueden insertar datos sin autenticación

### 3. Encriptación
- **En tránsito:** TLS 1.3
- **En reposo:** Encriptación AES-256 de Supabase

## Referencias

- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Supabase Documentation](https://supabase.com/docs)
- [Database Schema Best Practices](https://www.postgresql.org/docs/current/tutorial-design.html)
