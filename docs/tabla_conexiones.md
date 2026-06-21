# TABLA DE CONEXIONES - Circuito Real Actual

## Descripción General

Este documento contiene la tabla completa de conexiones del ESP32 con todos los componentes del proyecto IoT Smart Home, según el circuito real actual implementado.

## Conexiones del Circuito Real

| Componente | Pin del Módulo | ESP32 Pin | Tipo de Pin | GPIO | Función | Notas |
|------------|----------------|-----------|-------------|------|---------|-------|
| **MQ-2 Gas** | AO | ADC1_CH4 | Analógico | GPIO 32 | Lectura de gas | 0-4095, >1000 = alerta |
| MQ-2 | VCC | 5V | Alimentación | - | VCC | Alimentación externa |
| MQ-2 | GND | GND | Tierra | - | GND | Tierra común |
| **Sensor Agua/Lluvia** | AO | ADC1_CH6 | Analógico | GPIO 34 | Lectura de humedad | 0-4095, <2800 = agua |
| Sensor Agua | VCC | 3.3V | Alimentación | - | VCC | Alimentación |
| Sensor Agua | GND | GND | Tierra | - | GND | Tierra común |
| **Potenciómetro** | Pin central | ADC1_CH7 | Analógico | GPIO 35 | Lectura de valor | 0-4095 |
| Potenciómetro | Extremo 1 | 3.3V | Alimentación | - | VCC | Alimentación positiva |
| Potenciómetro | Extremo 2 | GND | Tierra | - | GND | Tierra común |
| **LED de Alerta** | Ánodo (+) | GPIO 22 | Digital | GPIO 22 | Indicación visual | Requiere resistencia 220Ω |
| LED | Cátodo (-) | GND | Tierra | - | GND | Tierra común |
| **Buzzer/Timbre** | Positivo (+) | GPIO 27 | Digital | GPIO 27 | Alerta sonora | Resistencia 100Ω opcional |
| Buzzer | Negativo (-) | GND | Tierra | - | GND | Tierra común |
| **Botón/Timbre** | Pin 1 | GPIO 25 | Digital | GPIO 25 | Entrada digital | Pull-down |
| Botón | Pin 2 | GND | Tierra | - | GND | Tierra común |
| **RFID RC522** | SDA/SS | GPIO 5 | Digital | GPIO 5 | SPI Chip Select | Slave Select |
| RC522 | SCK | GPIO 18 | Digital | GPIO 18 | SPI Clock | Serial Clock |
| RC522 | MOSI | GPIO 23 | Digital | GPIO 23 | SPI Master Out | Master Out Slave In |
| RC522 | MISO | GPIO 19 | Digital | GPIO 19 | SPI Master In | Master In Slave Out |
| RC522 | RST | GPIO 16 | Digital | GPIO 16 | Reset | Reset del módulo |
| RC522 | 3.3V | 3.3V | Alimentación | - | VCC | CRÍTICO: NO 5V |
| RC522 | GND | GND | Tierra | - | GND | Tierra común |

## Notas Importantes

- ⚠️ **CRÍTICO**: RC522 debe alimentarse obligatoriamente con 3.3V, NO 5V
- ⚠️ **CRÍTICO**: Todos los GND deben estar conectados en común
- ⚠️ **CRÍTICO**: MQ-2 se alimenta a 5V para mayor sensibilidad
- El botón/timbre usa GPIO 25 con configuración pull-down
- LED requiere resistencia de 220Ω o 330Ω
- Buzzer activo puede usarse directo o con resistencia 100Ω

## Resumen de Pines ESP32

### Pines ADC (Analógicos)
| GPIO | Función | Notas |
|------|---------|-------|
| GPIO 32 | MQ-2 (AO) | ADC1_CH4, 0-4095 |
| GPIO 34 | Sensor Agua (AO) | ADC1_CH6, 0-4095 |
| GPIO 35 | Potenciómetro | ADC1_CH7, 0-4095 |

### Pines Digitales
| GPIO | Función | Tipo | Notas |
|------|---------|------|-------|
| GPIO 5 | RC522 SDA/SS | SPI | Chip Select |
| GPIO 16 | RC522 RST | Digital | Reset |
| GPIO 18 | RC522 SCK | SPI | Clock |
| GPIO 19 | RC522 MISO | SPI | Master In |
| GPIO 22 | LED | Salida | Requiere resistencia |
| GPIO 23 | RC522 MOSI | SPI | Master Out |
| GPIO 25 | Botón/Timbre | Entrada | Pull-down |
| GPIO 27 | Buzzer | Salida | Resistencia opcional |

### Pines de Alimentación
| Pin | Función | Notas |
|-----|---------|-------|
| 3.3V | Alimentación 3.3V | Máximo 500 mA |
| 5V | Alimentación 5V | Desde USB |
| GND | Tierra | Conectar todos los GND |

## Umbrales del Sistema

### Gas MQ-2
- **Gas ON**: 1000
- **Gas OFF**: 950

### Agua/Lluvia
- **Agua ON**: 2800
- **Agua OFF**: 3200

## Device ID

- **Device ID**: esp32_001

## UID RFID Autorizado

- **UID Autorizado**: 3CB70939
