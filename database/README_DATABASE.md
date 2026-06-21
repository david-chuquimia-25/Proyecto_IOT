# Base de Datos - Proyecto IoT Smart Home

## Descripción

Este directorio contiene los archivos SQL relacionados con la base de datos del proyecto IoT Smart Home.

## Archivos

### schema_sensor_data.sql
- **Descripción**: Schema de la tabla `sensor_data` usada por el ESP32
- **Uso**: Esta es la tabla principal donde el ESP32 envía datos en tiempo real
- **Campos principales**:
  - `id`: Identificador único
  - `gas_value`: Valor del sensor MQ-2 (0-4095)
  - `rain_detected`: Indicador de lluvia/agua (boolean)
  - `pot_value`: Valor del potenciómetro (0-4095)
  - `button_pressed`: Indicador del botón/timbre (boolean)
  - `device_id`: Identificador del dispositivo (esp32_001)
  - `created_at`: Timestamp del registro

### schema.sql
- **Descripción**: Schema adicional con tablas para funcionalidades extendidas
- **Contenido**: Tablas como `sensor_readings`, `alerts`, `users`, etc.
- **Uso**: Puede ser usado para funcionalidades adicionales del sistema

### Archivos de usuarios y seguridad
- `create_demo_users.sql`: Creación de usuarios demo
- `create_web_users.sql`: Creación de usuarios web
- `fix_rls_registration.sql`: Fix para Row Level Security
- `backup_retention.sql`: Política de retención de backups

## Configuración de Supabase

El proyecto usa Supabase como base de datos PostgreSQL en la nube.

### Variables de Entorno
- `SUPABASE_URL`: URL del proyecto Supabase
- `SUPABASE_ANON_KEY`: Clave anónima para acceso público
- `SUPABASE_SERVICE_ROLE_KEY`: Clave de servicio para acceso administrativo

### Seguridad
- Use Row Level Security (RLS) en Supabase
- No exponga la service role key en el frontend
- Use la anon key para acceso público limitado

## Notas Importantes

- La tabla `sensor_data` es la tabla principal usada por el ESP32
- El ESP32 envía datos cada 10 segundos a esta tabla
- La aplicación Flask consulta esta tabla para mostrar datos en tiempo real
- Mantenga los índices para optimizar el rendimiento
