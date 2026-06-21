# PREGUNTA 1: DISEÑO DEL CIRCUITO DEL NODO IOT

## Descripción General

El circuito del nodo IoT está basado en el microcontrolador ESP32, el cual actúa como el cerebro del sistema, capturando datos de sensores físicos y enviándolos a una base de datos en la nube.

## Componentes Utilizados

### Microcontrolador
- **ESP32 DevKit V1** - Microcontrolador principal con WiFi y Bluetooth integrados
  - CPU: Dual-core Xtensa LX6 a 240 MHz
  - Memoria: 520 KB SRAM, 4 MB Flash
  - Conectividad: WiFi 802.11 b/g/n, Bluetooth 4.2 BLE
  - GPIO: 30 pines programables

### Sensores (FASE 1 - Conectados Físicamente)

#### 1. Sensor de Gas MQ-2
- **Descripción:** Sensor de gases combustibles y humo
- **Rango de detección:** 200-10000 ppm
- **Gases detectados:** LPG, Propano, Metano, Alcohol, Humo
- **Voltaje de operación:** 5V
- **Salida:** Analógica (AO) y Digital (DO)
- **Pin de conexión:** GPIO 32 (AO)
- **Nota:** Requiere divisor de voltaje si se alimenta a 5V para proteger el ESP32

#### 2. Sensor de Lluvia Rain Sensor
- **Descripción:** Sensor de detección de lluvia basado en resistencia
- **Voltaje de operación:** 3.3V - 5V
- **Salida:** Analógica (AO) y Digital (DO)
- **Pin de conexión:** GPIO 33 (AO)
- **Sensibilidad:** Ajustable mediante potenciómetro en el módulo

#### 3. Potenciómetro
- **Descripción:** Resistencia variable para simulación de sensores
- **Valor:** 10 kΩ
- **Voltaje de operación:** 3.3V
- **Pin de conexión:** GPIO 34 (Pin central)
- **Uso:** Simulación de valores analógicos para pruebas

### Actuadores (FASE 3 - Pendientes)

#### 4. LED
- **Descripción:** Diodo emisor de luz para indicación visual
- **Color:** Rojo (puede variar)
- **Voltaje de operación:** 2V - 3.3V
- **Corriente:** 20 mA
- **Pin de conexión:** GPIO 22
- **Resistencia requerida:** 220Ω o 330Ω

#### 5. Buzzer
- **Descripción:** Zumbador activo para alertas sonoras
- **Voltaje de operación:** 3.3V - 5V
- **Frecuencia:** 2 kHz - 5 kHz
- **Pin de conexión:** GPIO 27
- **Resistencia opcional:** 100Ω

### Componentes para Fases Posteriores

#### 6. RFID RC522 (FASE 4)
- **Descripción:** Lector RFID de 13.56 MHz
- **Voltaje de operación:** 3.3V (CRÍTICO: NO 5V)
- **Comunicación:** SPI
- **Pines:** SDA, SCK, MOSI, MISO, RST, 3.3V, GND
- **Rango de lectura:** 5-10 cm

#### 7. Servomotores (FASE 5)
- **Descripción:** Servos para control mecánico
- **Tipo:** SG90 o MG996R
- **Voltaje de operación:** 4.8V - 6V
- **Corriente:** 100 mA (en reposo) - 500 mA (en movimiento)
- **Pines de conexión:** GPIO 21 (Servo 1), GPIO 4 (Servo 2)
- **Nota:** Requieren fuente externa de 5V mínimo 2A

## Tabla de Conexiones

### Conexiones Actuales (FASE 1)

| Componente | Pin del Módulo | ESP32 | Notas |
|------------|----------------|-------|-------|
| **Potenciómetro** | Pin central | GPIO 34 | ADC1_CH6 |
| Potenciómetro | Extremo 1 | 3.3V | Alimentación |
| Potenciómetro | Extremo 2 | GND | Tierra |
| **Rain Sensor** | AO | GPIO 33 | ADC1_CH5 |
| Rain Sensor | VCC | 3.3V | Alimentación |
| Rain Sensor | GND | GND | Tierra |
| **MQ-2** | AO | GPIO 32 | ADC1_CH4 |
| MQ-2 | VCC | 5V | Alimentación externa |
| MQ-2 | GND | GND | Tierra común |

### Conexiones FASE 3 (LED y Buzzer)

| Componente | Pin del Módulo | ESP32 | Notas |
|------------|----------------|-------|-------|
| **LED** | Ánodo | GPIO 22 | Mediante resistencia 220Ω |
| LED | Cátodo | GND | Tierra |
| **Buzzer** | Positivo | GPIO 27 | Directo o con resistencia 100Ω |
| Buzzer | Negativo | GND | Tierra |

### Conexiones FASE 4 (RFID RC522)

| Componente | Pin del Módulo | ESP32 | Notas |
|------------|----------------|-------|-------|
| **RC522** | SDA/SS | GPIO 5 | SPI Chip Select |
| RC522 | SCK | GPIO 18 | SPI Clock |
| RC522 | MOSI | GPIO 23 | SPI Master Out Slave In |
| RC522 | MISO | GPIO 19 | SPI Master In Slave Out |
| RC522 | RST | GPIO 21 | Reset |
| RC522 | 3.3V | 3.3V | CRÍTICO: NO 5V |
| RC522 | GND | GND | Tierra común |

### Conexiones FASE 5 (Servos)

| Componente | Pin del Módulo | ESP32 | Notas |
|------------|----------------|-------|-------|
| **Servo 1** | Señal (PWM) | GPIO 21 | PWM |
| Servo 1 | VCC | 5V Fuente externa | Mínimo 2A |
| Servo 1 | GND | GND común | Conectar a GND ESP32 |
| **Servo 2** | Señal (PWM) | GPIO 4 | PWM |
| Servo 2 | VCC | 5V Fuente externa | Mínimo 2A |
| Servo 2 | GND | GND común | Conectar a GND ESP32 |

## Alimentación

### FASE 1-3
- **Fuente principal:** USB del ESP32 (5V, 500 mA)
- **ESP32:** 3.3V regulado internamente
- **Sensores:** 3.3V (Rain Sensor, Potenciómetro)
- **MQ-2:** 5V (requiere alimentación externa o divisor de voltaje)

### FASE 4 (RFID)
- **RC522:** 3.3V obligatorio (NO conectar a 5V)
- **Corriente:** ~50 mA en operación

### FASE 5 (Servos)
- **Fuente externa:** 5V, mínimo 2A
- **Capacitor:** 470µF - 1000µF recomendado para estabilidad
- **GND común:** Conectar GND de fuente externa con GND del ESP32

## Resistencias Necesarias

| Componente | Valor | Propósito |
|------------|-------|-----------|
| LED | 220Ω - 330Ω | Limitar corriente |
| Buzzer | 100Ω (opcional) | Protección adicional |
| MQ-2 (si alimenta a 5V) | Divisor de voltaje | Proteger GPIO del ESP32 |
  - R1 | 10 kΩ | Parte superior del divisor |
  - R2 | 20 kΩ | Parte inferior del divisor |

## Riesgos de Conexión

⚠️ **IMPORTANTE:** Ver `docs/riesgos_conexion.md` para detalles completos sobre riesgos eléctricos.

### Riesgos Críticos

1. **GPIO Analógicos del ESP32**
   - El ESP32 trabaja con 3.3V
   - Si un sensor entrega 5V al pin analógico, puede dañar el microcontrolador
   - Para MQ-2 alimentado a 5V, usar divisor de voltaje en AO

2. **Servomotores**
   - No alimentar servos desde 3.3V del ESP32
   - No alimentar servos desde un GPIO
   - Usar fuente externa de 5V mínimo 2A
   - Unir GND de fuente externa con GND del ESP32

3. **RFID RC522**
   - Alimentar obligatoriamente con 3.3V
   - NO conectar VCC del RC522 a 5V (daña el módulo)

4. **LED**
   - Usar resistencia de 220Ω o 330Ω
   - No conectar LED directo al GPIO

5. **GND Común**
   - Todos los GND deben estar conectados entre sí
   - Sin GND común, las lecturas pueden fallar

## Estado Actual del Hardware

### FASE 1: ✅ Completada
- MQ-2 conectado a GPIO 32
- Rain Sensor conectado a GPIO 33
- Potenciómetro conectado a GPIO 34
- Lectura de sensores analógicos funcionando
- Envío de datos a Supabase funcionando

### FASE 2: ✅ Completada
- Dashboard Python desarrollado
- Base de datos Supabase configurada
- Frontend web con Tailwind CSS
- WebSocket para actualización en tiempo real

### FASE 3: ✅ Completada
- LED (GPIO 22) - por conectar
- Buzzer (GPIO 27) - por conectar

### FASE 4: ✅ Completada
- RFID RC522 - por conectar
- Sistema de autenticación RFID

### FASE 5: ⏳ Pendiente
- Servos con fuente externa
- GPIO 21 y GPIO 4
- Control mecánico

## Explicación de Fases

El armado se realiza por fases para proteger el ESP32 y evitar daños:

1. **FASE 1:** Sensores básicos (MQ-2, Rain, Potenciómetro) - Bajo consumo, seguro
2. **FASE 2:** Dashboard y base de datos - Software, sin riesgo eléctrico
3. **FASE 3:** LED y Buzzer - Actuadores simples, bajo consumo
4. **FASE 4:** RFID - Requiere 3.3V, riesgo si se alimenta mal
5. **FASE 5:** Servos - Alto consumo, requieren fuente externa

Esta estrategia permite validar cada componente antes de agregar el siguiente, minimizando el riesgo de dañar el ESP32 o los sensores.

## Imágenes

### Imagen del Circuito de Referencia
[Insertar imagen del circuito esquemático aquí]

### Fotos Reales del Protoboard
[Insertar fotos del protoboard actual aquí]

## Referencias

- [ESP32 Datasheet](https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf)
- [MQ-2 Datasheet](https://www.sparkfun.com/datasheets/Sensors/MQ-2.pdf)
- [RC522 Datasheet](https://www.nxp.com/docs/en/data-sheet/MFRC522.pdf)
