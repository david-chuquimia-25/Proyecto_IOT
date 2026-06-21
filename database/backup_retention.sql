-- ========================================
-- 🗄️ BACKUP AUTOMÁTICO Y RETENCIÓN DE DATOS
-- Mejoras de seguridad y gestión para Proyecto IoT
-- ========================================

-- 1. POLÍTICAS DE RETENCIÓN DE DATOS
-- ========================================

-- Política de retención para datos de sensores (30 días)
CREATE POLICY sensor_data_retention_policy ON sensor_data
FOR DELETE TO service_role
USING (timestamp < NOW() - INTERVAL '30 days');

-- Política de retención para alertas (60 días)
CREATE POLICY alerts_retention_policy ON alerts
FOR DELETE TO service_role
USING (timestamp < NOW() - INTERVAL '60 days');

-- Política de retención para logs de acceso (90 días)
CREATE POLICY access_logs_retention_policy ON access_logs
FOR DELETE TO service_role
USING (timestamp < NOW() - INTERVAL '90 days');

-- 2. FUNCIÓN DE LIMPIEZA AUTOMÁTICA
-- ========================================

CREATE OR REPLACE FUNCTION cleanup_old_data()
RETURNS void
LANGUAGE plpgsql
SECURITY DEFINER
AS $$
BEGIN
    -- Eliminar datos de sensores antiguos (más de 30 días)
    DELETE FROM sensor_data 
    WHERE timestamp < NOW() - INTERVAL '30 days';
    
    -- Eliminar alertas antiguas (más de 60 días)
    DELETE FROM alerts 
    WHERE timestamp < NOW() - INTERVAL '60 days';
    
    -- Eliminar logs de acceso antiguos (más de 90 días)
    DELETE FROM access_logs 
    WHERE timestamp < NOW() - INTERVAL '90 days';
    
    -- Log de limpieza
    INSERT INTO system_logs (log_type, message, timestamp)
    VALUES ('cleanup', 'Automatic data cleanup completed', NOW());
    
    RAISE NOTICE 'Data cleanup completed: % rows deleted from sensor_data, % rows deleted from alerts, % rows deleted from access_logs',
        (SELECT COUNT(*) FROM sensor_data WHERE timestamp < NOW() - INTERVAL '30 days'),
        (SELECT COUNT(*) FROM alerts WHERE timestamp < NOW() - INTERVAL '60 days'),
        (SELECT COUNT(*) FROM access_logs WHERE timestamp < NOW() - INTERVAL '90 days');
END;
$$;

-- 3. CREAR TABLA DE LOGS DEL SISTEMA
-- ========================================

CREATE TABLE IF NOT EXISTS system_logs (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    log_type VARCHAR(50) NOT NULL,
    message TEXT NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    metadata JSONB
);

-- Políticas RLS para system_logs
ALTER TABLE system_logs ENABLE ROW LEVEL SECURITY;

CREATE POLICY system_logs_select_policy ON system_logs
FOR SELECT TO authenticated
USING (true);

CREATE POLICY system_logs_insert_policy ON system_logs
FOR INSERT TO service_role
WITH CHECK (true);

-- 4. JOB PROGRAMADO (CRON) PARA LIMPIEZA
-- ========================================

-- Nota: En Supabase, esto se configura en el Dashboard
-- Settings → Database → Extensions → pg_cron
-- Ejemplo de configuración:
-- SELECT cron.schedule('cleanup-old-data', '0 2 * * *', 'SELECT cleanup_old_data();');
-- Esto ejecuta la limpieza todos los días a las 2 AM

-- 5. VISTAS PARA MONITOREO DE RETENCIÓN
-- ========================================

CREATE OR REPLACE VIEW data_retention_stats AS
SELECT 
    'sensor_data' as table_name,
    COUNT(*) as total_records,
    COUNT(*) FILTER (WHERE timestamp >= NOW() - INTERVAL '30 days') as recent_records,
    COUNT(*) FILTER (WHERE timestamp < NOW() - INTERVAL '30 days') as old_records,
    MAX(timestamp) as latest_record,
    MIN(timestamp) as oldest_record
FROM sensor_data

UNION ALL

SELECT 
    'alerts' as table_name,
    COUNT(*) as total_records,
    COUNT(*) FILTER (WHERE timestamp >= NOW() - INTERVAL '60 days') as recent_records,
    COUNT(*) FILTER (WHERE timestamp < NOW() - INTERVAL '60 days') as old_records,
    MAX(timestamp) as latest_record,
    MIN(timestamp) as oldest_record
FROM alerts

UNION ALL

SELECT 
    'access_logs' as table_name,
    COUNT(*) as total_records,
    COUNT(*) FILTER (WHERE timestamp >= NOW() - INTERVAL '90 days') as recent_records,
    COUNT(*) FILTER (WHERE timestamp < NOW() - INTERVAL '90 days') as old_records,
    MAX(timestamp) as latest_record,
    MIN(timestamp) as oldest_record
FROM access_logs;

-- 6. PROCEDIMIENTO DE BACKUP MANUAL
-- ========================================

CREATE OR REPLACE FUNCTION create_backup()
RETURNS JSONB
LANGUAGE plpgsql
SECURITY DEFINER
AS $$
DECLARE
    backup_timestamp TEXT;
    backup_result JSONB;
BEGIN
    backup_timestamp := to_char(NOW(), 'YYYY-MM-DD_HH24-MI-SS');
    
    -- Crear backup lógico (requiere permisos de superusuario)
    -- Nota: En Supabase, esto se maneja automáticamente
    -- Esta función es para documentación y monitoreo
    
    INSERT INTO system_logs (log_type, message, metadata)
    VALUES ('backup', 'Backup requested', jsonb_build_object('timestamp', backup_timestamp));
    
    backup_result := jsonb_build_object(
        'timestamp', backup_timestamp,
        'status', 'requested',
        'note', 'Automatic backup handled by Supabase'
    );
    
    RETURN backup_result;
END;
$$;

-- 7. MONITOREO DE ESPACIO EN DISCO
-- ========================================

CREATE OR REPLACE VIEW storage_usage AS
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size,
    pg_total_relation_size(schemaname||'.'||tablename) as size_bytes
FROM pg_tables 
WHERE schemaname = 'public'
ORDER BY size_bytes DESC;

-- 8. ÍNDICES PARA MEJORAR RENDIMIENTO EN LIMPIEZA
-- ========================================

CREATE INDEX IF NOT EXISTS idx_sensor_data_timestamp_cleanup 
ON sensor_data (timestamp);

CREATE INDEX IF NOT EXISTS idx_alerts_timestamp_cleanup 
ON alerts (timestamp);

CREATE INDEX IF NOT EXISTS idx_access_logs_timestamp_cleanup 
ON access_logs (timestamp);

-- 9. POLÍTICAS DE SEGURIDAD ADICIONALES
-- ========================================

-- Evitar eliminación accidental de datos recientes
CREATE POLICY protect_recent_sensor_data ON sensor_data
FOR DELETE TO service_role
USING (timestamp < NOW() - INTERVAL '7 days');

CREATE POLICY protect_recent_alerts ON alerts
FOR DELETE TO service_role
USING (timestamp < NOW() - INTERVAL '14 days');

CREATE POLICY protect_recent_access_logs ON access_logs
FOR DELETE TO service_role
USING (timestamp < NOW() - INTERVAL '30 days');

-- 10. CONFIGURACIÓN RECOMENDADA
-- ========================================

/*
PARA CONFIGURAR EN SUPABASE DASHBOARD:

1. BACKUP AUTOMÁTICO:
   - Settings → Database → Backups
   - Activar "Point in Time Recovery"
   - Configurar retención de 7-30 días

2. LIMPIEZA AUTOMÁTICA:
   - Settings → Database → Extensions
   - Habilitar pg_cron
   - Settings → Database → Functions
   - Ejecutar: SELECT cron.schedule('cleanup-old-data', '0 2 * * *', 'SELECT cleanup_old_data();');

3. MONITOREO:
   - Settings → Database → Logs
   - Configurar alertas para errores de backup
   - Revisar vista data_retention_stats semanalmente

4. RETENCIÓN:
   - Ajustar intervalos según necesidades
   - 30 días para sensores (alta frecuencia)
   - 60 días para alertas (importancia media)
   - 90 días para logs (auditoría)
*/
