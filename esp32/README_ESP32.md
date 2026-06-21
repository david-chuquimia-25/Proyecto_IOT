# ESP32 - Código de Referencia

⚠️ **IMPORTANTE:** Este código es SOLO de referencia. El código final de MicroPython que se cargará en Thonny se trabajará por separado.

## Archivos

- `main_REFERENCIA.py` - Código de referencia para el ESP32
- `config.example.py` - Plantilla de configuración (copia a config.py con tus credenciales)

## Sensores Conectados (FASE 1)

Actualmente en el protoboard están conectados físicamente:

1. **Sensor de Gas MQ-2** - GPIO 32
2. **Sensor de Lluvia Rain Sensor** - GPIO 33
3. **Potenciómetro** - GPIO 34

## Fases de Desarrollo

### FASE 1: ✅ Completada
- MQ-2 + Rain Sensor + Potenciómetro
- Lectura de sensores analógicos
- Envío de datos a Supabase

### FASE 2: 🔄 En Progreso
- Dashboard Python
- Base de datos Supabase
- Frontend web

### FASE 3: ⏳ Pendiente
- LED (GPIO 22)
- Buzzer (GPIO 27)

### FASE 4: ⏳ Pendiente
- RFID RC522

### FASE 5: ⏳ Pendiente
- Servos con fuente externa
- GPIO 21 y GPIO 4

## Seguridad Eléctrica

⚠️ **IMPORTANTE:** Los servos requieren fuente externa de 5V mínimo 2A. No alimentar servos desde el ESP32.

Ver `../docs/riesgos_conexion.md` para más detalles.

## Configuración

1. Copia `config.example.py` a `config.py`
2. Completa con tus credenciales reales
3. No subas `config.py` a repositorios públicos

## Notas

- El código final de Thonny se trabajará por separado
- Este archivo es solo para referencia y documentación
- Los servos se mantienen desactivados hasta tener fuente externa
