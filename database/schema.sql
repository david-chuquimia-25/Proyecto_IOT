-- Database Schema for IoT System
-- Supabase SQL Script
-- Estructura optimizada para sensores: MQ-2, Rain Sensor, Potenciómetro, LED, Buzzer

-- Tabla principal de lecturas de sensores
CREATE TABLE IF NOT EXISTS sensor_readings (
    id BIGSERIAL PRIMARY KEY,
    device_id VARCHAR(50) NOT NULL DEFAULT 'esp32_001',
    
    -- Sensor de Gas MQ-2
    gas_raw INTEGER,
    gas_percentage NUMERIC(5,2),
    gas_alert BOOLEAN DEFAULT FALSE,
    
    -- Sensor de Lluvia
    rain_raw INTEGER,
    rain_percentage NUMERIC(5,2),
    rain_detected BOOLEAN DEFAULT FALSE,
    
    -- Potenciómetro
    pot_raw INTEGER,
    pot_percentage NUMERIC(5,2),
    pot_angle NUMERIC(5,2),
    
    -- Actuadores (LED y Buzzer)
    led_state BOOLEAN DEFAULT FALSE,
    buzzer_state BOOLEAN DEFAULT FALSE,
    
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Tabla de alertas
CREATE TABLE IF NOT EXISTS alerts (
    id BIGSERIAL PRIMARY KEY,
    device_id VARCHAR(50) NOT NULL DEFAULT 'esp32_001',
    alert_type VARCHAR(50) NOT NULL,
    message TEXT,
    severity VARCHAR(20) DEFAULT 'medium',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Tabla de usuarios RFID (para fase 4)
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    rfid_uid VARCHAR(50) UNIQUE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Tabla de logs de acceso RFID (para fase 4)
CREATE TABLE IF NOT EXISTS access_logs (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    rfid_uid VARCHAR(20) NOT NULL,
    access_granted BOOLEAN NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    device_id VARCHAR(50) DEFAULT 'esp32_001'
);

-- Crear índices para optimización
CREATE INDEX IF NOT EXISTS idx_sensor_readings_created_at ON sensor_readings(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_sensor_readings_device_id ON sensor_readings(device_id);
CREATE INDEX IF NOT EXISTS idx_alerts_created_at ON alerts(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_alerts_type ON alerts(alert_type);
CREATE INDEX IF NOT EXISTS idx_users_rfid ON users(rfid_uid);
CREATE INDEX IF NOT EXISTS idx_access_logs_timestamp ON access_logs(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_access_logs_user ON access_logs(user_id);

-- Habilitar Row Level Security (RLS)
ALTER TABLE sensor_readings ENABLE ROW LEVEL SECURITY;
ALTER TABLE alerts ENABLE ROW LEVEL SECURITY;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE access_logs ENABLE ROW LEVEL SECURITY;

-- Políticas RLS para sensor_readings
CREATE POLICY "Allow sensor data insertion" ON sensor_readings FOR INSERT WITH CHECK (true);
CREATE POLICY "Allow sensor data reading" ON sensor_readings FOR SELECT USING (true);

-- Políticas RLS para alerts
CREATE POLICY "Allow alert insertion" ON alerts FOR INSERT WITH CHECK (true);
CREATE POLICY "Allow alert reading" ON alerts FOR SELECT USING (true);

-- Políticas RLS para users
CREATE POLICY "Users can view own data" ON users FOR SELECT USING (auth.uid() = id);
CREATE POLICY "Users can update own data" ON users FOR UPDATE USING (auth.uid() = id);

-- Políticas RLS para access_logs
CREATE POLICY "Allow access log insertion" ON access_logs FOR INSERT WITH CHECK (true);
CREATE POLICY "Allow access log reading" ON access_logs FOR SELECT USING (true);

-- Función para crear alertas de gas automáticamente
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

-- Trigger para alertas de gas
DROP TRIGGER IF EXISTS gas_alert_trigger ON sensor_readings;
CREATE TRIGGER gas_alert_trigger
    AFTER INSERT ON sensor_readings
    FOR EACH ROW
    EXECUTE FUNCTION create_gas_alert();

-- Función para crear alertas de lluvia automáticamente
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

-- Trigger para alertas de lluvia
DROP TRIGGER IF EXISTS rain_alert_trigger ON sensor_readings;
CREATE TRIGGER rain_alert_trigger
    AFTER INSERT ON sensor_readings
    FOR EACH ROW
    EXECUTE FUNCTION create_rain_alert();

-- Insertar usuarios de prueba para RFID
INSERT INTO users (email, rfid_uid) VALUES
('admin@iot-system.com', 'A1B2C3D4E5'),
('user1@iot-system.com', 'F6G7H8I9J0'),
('user2@iot-system.com', 'K1L2M3N4O5')
ON CONFLICT (rfid_uid) DO NOTHING;
