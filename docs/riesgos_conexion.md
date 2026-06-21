# RIESGOS DE CONEXIÓN ELÉCTRICA

⚠️ **IMPORTANTE:** Este documento describe los riesgos eléctricos críticos al conectar componentes al ESP32. Lea atentamente antes de realizar cualquier conexión.

## Riesgo 1: Quemar GPIO Analógicos del ESP32

### Descripción
El ESP32 trabaja con lógica de 3.3V. Si un sensor entrega 5V a un pin analógico, puede dañar permanentemente el microcontrolador.

### Causa
- Alimentar sensores a 5V y conectar su salida analógica directamente a un GPIO del ESP32
- El ESP32 no tolera voltajes superiores a 3.3V en sus pines

### Componentes Afectados
- **MQ-2:** Si se alimenta a 5V, su salida AO puede entregar hasta 5V
- **Otros sensores:** Cualquier sensor alimentado a 5V con salida analógica

### Solución
- **Divisor de voltaje:** Usar divisor de voltaje en la salida AO del MQ-2
  - R1: 10 kΩ (parte superior)
  - R2: 20 kΩ (parte inferior)
  - Fórmula: Vout = Vin * (R2 / (R1 + R2))
  - Con 5V: Vout = 5V * (20k / (10k + 20k)) = 3.33V (seguro)
- **Alternativa:** Alimentar MQ-2 a 3.3V (menos sensible pero más seguro)

### Verificación
- Medir voltaje en AO con multímetro antes de conectar al ESP32
- El voltaje no debe exceder 3.3V

---

## Riesgo 2: Daños por Servomotores

### Descripción
Los servomotores consumen mucha corriente y pueden causar reinicios, brownout o daños permanentes si se alimentan incorrectamente.

### Causa
- Alimentar servos desde 3.3V del ESP32 (insuficiente corriente)
- Alimentar servos desde un GPIO del ESP32 (no diseñado para alta corriente)
- No usar fuente externa de alimentación

### Componentes Afectados
- **SG90:** Consume ~100 mA en reposo, hasta 500 mA en movimiento
- **MG996R:** Consume ~200 mA en reposo, hasta 1.5 A en movimiento
- **ESP32:** Puede dañarse si se intenta alimentar servos desde sus pines

### Solución
- **Fuente externa:** Usar fuente externa de 5V, mínimo 2A
- **Capacitor:** Agregar capacitor de 470µF o 1000µF para estabilidad
- **GND común:** Conectar GND de fuente externa con GND del ESP32
- **Separación de alimentación:** No conectar VCC de servos al ESP32

### Conexión Correcta
```
Fuente Externa 5V (2A+)
    ├── VCC → Servo 1 VCC
    ├── VCC → Servo 2 VCC
    └── GND → Servo 1 GND
            └── Servo 2 GND
            └── ESP32 GND (común)

ESP32
    ├── GPIO 21 → Servo 1 Señal
    ├── GPIO 4 → Servo 2 Señal
    └── GND → Fuente externa GND (común)
```

### Verificación
- Medir consumo de corriente con multímetro
- Verificar que la fuente externa pueda suministrar la corriente requerida
- Verificar que no haya reinicios del ESP32 cuando los servos se mueven

---

## Riesgo 3: Dañar RFID RC522

### Descripción
El módulo RFID RC522 puede dañarse permanentemente si se alimenta con 5V en lugar de 3.3V.

### Causa
- Conectar VCC del RC522 a 5V
- El RC522 está diseñado para operar a 3.3V

### Componentes Afectados
- **RC522:** Puede dañarse permanentemente
- **ESP32:** Puede dañarse si hay retroalimentación

### Solución
- **Alimentación obligatoria:** Conectar VCC del RC522 a 3.3V
- **NO conectar a 5V:** Nunca conectar VCC del RC522 a 5V

### Conexión Correcta
```
ESP32 3.3V → RC522 3.3V
ESP32 GND → RC522 GND
```

### Verificación
- Verificar etiqueta del módulo RC522 (debe indicar 3.3V)
- Medir voltaje en VCC con multímetro antes de conectar

---

## Riesgo 4: Dañar LED

### Descripción
Un LED conectado directamente a un GPIO sin resistencia puede quemar el LED o dañar el GPIO del ESP32.

### Causa
- Conectar LED directamente al GPIO sin resistencia limitadora
- El LED consume más corriente de la que el GPIO puede suministrar

### Componentes Afectados
- **LED:** Puede quemarse
- **GPIO del ESP32:** Puede dañarse

### Solución
- **Resistencia obligatoria:** Usar resistencia de 220Ω o 330Ω
- **Cálculo:** R = (Vcc - Vled) / Iled
  - Con 3.3V, Vled = 2V, Iled = 20mA: R = (3.3 - 2) / 0.02 = 65Ω (mínimo)
  - Usar 220Ω o 330Ω para mayor seguridad

### Conexión Correcta
```
ESP32 GPIO 22 → 220Ω → LED Ánodo → LED Cátodo → GND
```

### Verificación
- Verificar que el LED no se queme (brillo excesivo)
- Medir corriente con multímetro (debe ser < 20 mA)

---

## Riesgo 5: Dañar Buzzer

### Descripción
Un buzzer activo conectado directamente puede consumir demasiada corriente y dañar el GPIO.

### Causa
- Conectar buzzer activo directamente al GPIO sin resistencia
- El buzzer puede consumir más corriente de la que el GPIO puede suministrar

### Componentes Afectados
- **Buzzer:** Puede dañarse
- **GPIO del ESP32:** Puede dañarse

### Solución
- **Resistencia opcional:** Usar resistencia de 100Ω para protección adicional
- **Verificar tipo:** Asegurarse de que sea un buzzer activo (tiene oscilador interno)

### Conexión Correcta
```
ESP32 GPIO 27 → 100Ω (opcional) → Buzzer Positivo → Buzzer Negativo → GND
```

### Verificación
- Medir corriente con multímetro (debe ser < 20 mA)
- Verificar que el buzzer suene correctamente

---

## Riesgo 6: Falta de GND Común

### Descripción
Sin un GND común, las lecturas de sensores pueden fallar, ser inestables o incorrectas.

### Causa
- No conectar todos los GND entre sí
- GND del ESP32, sensores, fuente externa y servos no están conectados

### Componentes Afectados
- **Todos los sensores:** Lecturas incorrectas o inestables
- **Servos:** Comportamiento errático
- **ESP32:** Comportamiento impredecible

### Solución
- **GND común obligatorio:** Conectar todos los GND entre sí
  - ESP32 GND
  - Sensores GND
  - Fuente externa GND
  - Servos GND

### Verificación
- Verificar con multímetro que todos los GND estén conectados (0V entre ellos)
- Verificar que no haya diferencia de potencial entre GNDs

---

## Riesgo 7: Cableado Desordenado

### Descripción
Un cableado desordenado puede causar cortocircuitos, lecturas incorrectas y dificultades para troubleshooting.

### Causa
- Mezclar cables de alimentación y señales
- No documentar cada conexión
- Usar cables del mismo color para todo

### Solución
- **Código de colores:**
  - Rojo: VCC / 5V
  - Negro: GND
  - Otros colores: Señales (azul, verde, amarillo, etc.)
- **Separación:** Separar cables de alimentación de cables de señales
- **Documentación:** Documentar cada conexión en tabla

### Verificación
- Revisar visualmente el cableado
- Verificar que no haya cables sueltos o en contacto indebido

---

## Checklist de Seguridad

### Antes de Conectar Cualquier Componente

- [ ] Verificar voltaje de alimentación del componente
- [ ] Verificar que el voltaje no exceda 3.3V para GPIOs del ESP32
- [ ] Usar divisor de voltaje si es necesario
- [ ] Usar resistencia para LEDs
- [ ] Usar resistencia opcional para buzzers
- [ ] Conectar todos los GND en común
- [ ] Usar fuente externa para servos
- [ ] No alimentar RC522 con 5V
- [ ] Documentar cada conexión
- [ ] Usar código de colores para cables

### Después de Conectar

- [ ] Medir voltaje en GPIOs con multímetro (no debe exceder 3.3V)
- [ ] Medir corriente de consumo
- [ ] Verificar que el ESP32 no se reinicie
- [ ] Verificar lecturas de sensores estables
- [ ] Verificar que no haya componentes calientes

---

## Recomendaciones Generales

### 1. Trabajar por Fases
- FASE 1: Sensores básicos (bajo consumo)
- FASE 2: Dashboard y base de datos (software)
- FASE 3: LED y Buzzer (actuadores simples)
- FASE 4: RFID (requiere 3.3V)
- FASE 5: Servos (requiere fuente externa)

### 2. Usar Protoboard para Pruebas
- Probar conexiones en protoboard antes de soldar
- Verificar funcionamiento antes de integrar

### 3. Documentar Todo
- Crear tabla de conexiones
- Tomar fotos del protoboard
- Documentar cualquier modificación

### 4. Tener Multímetro a Mano
- Medir voltajes antes de conectar
- Medir corrientes durante operación
- Verificar GND común

### 5. Tener Repuestos
- Tener ESP32 de repuesto
- Tener sensores de repuesto
- Tener resistencias de repuesto

---

## Referencias

- [ESP32 Datasheet - Electrical Characteristics](https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf)
- [MQ-2 Datasheet](https://www.sparkfun.com/datasheets/Sensors/MQ-2.pdf)
- [RC522 Datasheet](https://www.nxp.com/docs/en/data-sheet/MFRC522.pdf)
- [Servo Motor Basics](https://www.pololu.com/docs/0J63)

---

## Contacto en Caso de Emergencia

Si algo sale mal:
1. **Desconectar inmediatamente** la alimentación
2. **No tocar** componentes calientes
3. **Dejar enfriar** antes de inspeccionar
4. **Documentar** qué sucedió
5. **Consultar** este documento antes de reconectar
