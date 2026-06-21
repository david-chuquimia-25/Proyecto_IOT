# Modelo Matemático del Sistema IoT

## Descripción General

El sistema utiliza un **modelo de detección por umbrales con histéresis** aplicado a lecturas analógicas ADC.

## Principio de Funcionamiento

El ESP32 lee valores analógicos entre 0 y 4095 (resolución de 12 bits del ADC). Cada lectura se compara con umbrales calibrados para determinar el estado del sistema.

## Umbrales del Sistema

### Sensor de Gas MQ-2

- **Gas ON**: 1000
- **Gas OFF**: 950

**Lógica:**
- Si `gas_value > 1000`, se detecta gas (estado de alerta).
- Si `gas_value < 950`, vuelve a estado normal.
- Entre 950 y 1000, mantiene el estado anterior (histéresis).

### Sensor de Agua/Lluvia

- **Agua ON**: 2800
- **Agua OFF**: 3200

**Lógica:**
- Si `lectura de agua < 2800`, se detecta agua/lluvia.
- Si `lectura de agua > 3200`, vuelve a estado seco.
- Entre 2800 y 3200, mantiene el estado anterior (histéresis).

## Clasificación de Estados

Cada sensor se clasifica en estado binario:

- **Gas**: detectado / no detectado
- **Gas**: normal / alerta
- **Agua**: detectada / no detectada
- **Agua**: seco / mojado

## Cálculos Adicionales

### Porcentaje de Gas

```
gas_percentage = (gas_value / 4095) * 100
```

### Porcentaje del Potenciómetro

```
pot_percentage = (pot_value / 4095) * 100
```

## Estado de Actuadores

### LED de Alerta

- **ON**: Si `gas_alert = true`
- **OFF**: Si `gas_alert = false`

### Buzzer/Timbre

- **ON**: Si `gas_alert = true`
- **OFF**: Si `gas_alert = false`

## Ventajas del Modelo con Histéresis

1. **Evita cambios falsos** cerca del límite de detección
2. **Estabilidad** en las transiciones de estado
3. **Reducción de ruido** en las lecturas analógicas
4. **Mejor experiencia de usuario** con menos alertas espurias
