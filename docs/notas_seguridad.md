# Notas de Seguridad - Proyecto IoT Smart Home

## Advertencias Importantes

### Hardware

⚠️ **No alimentar servos desde 3.3V del ESP32**
- Los servos pueden consumir más corriente de la que el ESP32 puede proporcionar
- Use una fuente de alimentación externa para servos

⚠️ **RFID RC522 debe ir a 3.3V, no a 5V**
- El módulo RFID RC522 opera a 3.3V
- Conectarlo a 5V puede dañar el módulo permanentemente

⚠️ **Mantener GND común**
- Todos los dispositivos deben compartir el mismo GND
- Esto evita problemas de referencia y daños en los componentes

### Software y Seguridad de Datos

⚠️ **No exponer claves reales**
- Nunca commits claves de Supabase en repositorios públicos
- Use archivos .env para variables de entorno
- Agregue .env a .gitignore

⚠️ **Sistema educativo**
- Este sistema es educativo y no reemplaza sistemas profesionales de seguridad
- No dependa de este sistema para seguridad crítica
- Use sistemas certificados para aplicaciones de seguridad real

### Conexiones de Red

⚠️ **WiFi no seguro**
- El ESP32 se conecta a WiFi sin encriptación si está configurado así
- Use WPA2/WPA3 para redes WiFi en producción

⚠️ **Supabase**
- Use Row Level Security (RLS) en Supabase
- No use la service role key en el frontend
- Use la anon key para acceso público limitado

### Consideraciones de Producción

🔒 **Para uso en producción:**
- Implementar HTTPS en el servidor Flask
- Usar autenticación más robusta (OAuth, JWT)
- Implementar rate limiting en la API
- Usar base de datos con backup automático
- Implementar logging de seguridad
- Usar firewall y configuración de red adecuada

### Mantenimiento

🔧 **Mantenimiento regular:**
- Verificar conexiones físicas periódicamente
- Reemplazar sensores según especificaciones del fabricante
- Actualizar firmware del ESP32 cuando sea necesario
- Revisar logs del sistema para detectar anomalías

### Responsabilidad

⚠️ **El autor no es responsable de:**
- Daños a hardware por uso incorrecto
- Pérdida de datos por falta de backup
- Incidentes de seguridad por configuración inadecuada
- Uso del sistema en aplicaciones críticas sin validación profesional

## Recomendaciones

1. **Pruebas**: Realice pruebas exhaustivas antes del despliegue
2. **Backup**: Mantenga backups regulares de la base de datos
3. **Monitoreo**: Implemente monitoreo del sistema en producción
4. **Documentación**: Mantenga documentación actualizada
5. **Actualizaciones**: Mantenga el sistema actualizado con parches de seguridad
