# Defensa del Proyecto IoT - Smart Home

## Resumen del Proyecto

Este proyecto implementa un sistema de Casa Inteligente (Smart Home IoT) utilizando ESP32 como microcontrolador principal, sensores para monitoreo ambiental, y una aplicación web Flask para visualización en tiempo real.

## Arquitectura del Sistema

### Hardware

- **Microcontrolador**: ESP32 DevKit V1
- **Sensores**:
  - MQ-2 (Gas) - GPIO32
  - Sensor de agua/lluvia - GPIO34
  - Potenciómetro - GPIO35
- **Actuadores**:
  - LED de alerta - GPIO22
  - Buzzer/timbre - GPIO27
  - Botón/timbre - GPIO25
- **RFID**: RC522 - GPIO5, 18, 23, 19, 16

### Software

- **ESP32**: MicroPython para lectura de sensores y envío a Supabase
- **Backend**: Flask con Python para API y web
- **Base de Datos**: Supabase (PostgreSQL) para almacenamiento de datos
- **Frontend**: HTML, CSS, JavaScript con Chart.js para visualización

## Funcionalidades Principales

1. **Monitoreo en Tiempo Real**: Lectura continua de sensores cada 10 segundos
2. **Alertas Automáticas**: Detección de gas y lluvia con umbrales configurables
3. **Dashboard Web**: Interfaz web profesional para visualización de datos
4. **Control de Acceso**: Sistema de login con roles (admin, user, demo)
5. **Historial de Datos**: Registro y consulta de datos históricos
6. **Exportación CSV**: Capacidad de exportar datos para análisis

## Modelo Matemático

El sistema utiliza un **modelo de detección por umbrales con histéresis** para evitar cambios falsos cerca de los límites de detección.

- **Gas ON**: 1000, **Gas OFF**: 950
- **Agua ON**: 2800, **Agua OFF**: 3200

## Seguridad

- Autenticación de usuarios con contraseñas hasheadas
- Control de acceso basado en roles
- Conexión segura a Supabase con variables de entorno
- No exposición de claves en el frontend

## Escalabilidad

El sistema está diseñado para ser escalable:
- Múltiples dispositivos ESP32 pueden enviar datos a la misma tabla
- La arquitectura de API permite integración con otros sistemas
- La base de datos en Supabase puede manejar grandes volúmenes de datos

## Conclusiones

El proyecto implementa un sistema IoT completo y funcional que demuestra:
- Integración de hardware y software
- Comunicación en tiempo real
- Visualización de datos
- Control de acceso
- Escalabilidad y mantenibilidad
