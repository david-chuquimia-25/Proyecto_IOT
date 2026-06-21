-- Crear tabla de usuarios web para autenticación
CREATE TABLE IF NOT EXISTS web_users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(50) DEFAULT 'user',
    timezone VARCHAR(50) DEFAULT 'America/La_Paz',
    email_alerts BOOLEAN DEFAULT true,
    browser_notifications BOOLEAN DEFAULT false,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Habilitar RLS (Row Level Security)
ALTER TABLE web_users ENABLE ROW LEVEL SECURITY;

-- Política RLS para que los usuarios puedan ver su propio perfil
CREATE POLICY "Users can view own profile" ON web_users
    FOR SELECT USING (auth.uid()::text = id::text);

-- Política RLS para que los usuarios puedan insertar su propio registro (registro público)
CREATE POLICY "Enable insert for all users" ON web_users
    FOR INSERT WITH CHECK (true);

-- Política RLS para que los usuarios puedan actualizar su propio perfil
CREATE POLICY "Users can update own profile" ON web_users
    FOR UPDATE USING (auth.uid()::text = id::text);

-- Crear índices para mejor rendimiento
CREATE INDEX IF NOT EXISTS idx_web_users_email ON web_users(email);
CREATE INDEX IF NOT EXISTS idx_web_users_created_at ON web_users(created_at);

-- Trigger para actualizar updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_web_users_updated_at 
    BEFORE UPDATE ON web_users 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Verificar tabla creada
SELECT * FROM web_users LIMIT 1;
