-- Crear usuarios de demostración para la app web Flask
-- Ejecutar en el SQL Editor de Supabase con SERVICE ROLE

-- Deshabilitar RLS temporalmente para insertar usuarios
ALTER TABLE web_users DISABLE ROW LEVEL SECURITY;

-- Insertar usuarios de demostración con contraseñas hasheadas
INSERT INTO web_users (name, email, password, role, timezone) VALUES 
('Administrador IoT', 'admin@iot-system.com', '$2b$12$oCXhLZt/S0yGYJdW1xfM2uvvlV5n8iqaeC6PSa5FMZK7CTw4EErlK', 'admin', 'America/La_Paz'),
('Operador Sistema', 'operator@iot-system.com', '$2b$12$oCXhLZt/S0yGYJdW1xfM2uvvlV5n8iqaeC6PSa5FMZK7CTw4EErlK', 'operator', 'America/La_Paz'),
('Técnico IoT', 'tech@iot-system.com', '$2b$12$oCXhLZt/S0yGYJdW1xfM2uvvlV5n8iqaeC6PSa5FMZK7CTw4EErlK', 'tech', 'America/La_Paz'),
('Usuario Básico', 'user@iot-system.com', '$2b$12$oCXhLZt/S0yGYJdW1xfM2uvvlV5n8iqaeC6PSa5FMZK7CTw4EErlK', 'user', 'America/La_Paz'),
('Invitado Demo', 'demo@iot-system.com', '$2b$12$oCXhLZt/S0yGYJdW1xfM2uvvlV5n8iqaeC6PSa5FMZK7CTw4EErlK', 'guest', 'America/La_Paz')
ON CONFLICT (email) DO NOTHING;

-- Rehabilitar RLS
ALTER TABLE web_users ENABLE ROW LEVEL SECURITY;

-- Verificar usuarios creados
SELECT id, name, email, role, created_at FROM web_users;

-- Nota: La contraseña para todos los usuarios es: "iot123456"
-- El hash corresponde a "iot123456" usando bcrypt
