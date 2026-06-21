-- CORREGIR ERROR RLS - Permitir registro de usuarios
-- Ejecutar en SQL Editor de Supabase con SERVICE ROLE

-- 1. Deshabilitar RLS temporalmente para web_users
ALTER TABLE web_users DISABLE ROW LEVEL SECURITY;

-- 2. Crear política RLS que permite INSERT para todos (registro público)
DROP POLICY IF EXISTS "Enable insert for all users" ON web_users;
CREATE POLICY "Enable insert for all users" ON web_users
    FOR INSERT WITH CHECK (true);

-- 3. Crear política RLS que permite SELECT para usuarios autenticados
DROP POLICY IF EXISTS "Users can view own profile" ON web_users;
CREATE POLICY "Users can view own profile" ON web_users
    FOR SELECT USING (auth.uid()::text = id::text);

-- 4. Crear política RLS que permite UPDATE para usuarios autenticados
DROP POLICY IF EXISTS "Users can update own profile" ON web_users;
CREATE POLICY "Users can update own profile" ON web_users
    FOR UPDATE USING (auth.uid()::text = id::text);

-- 5. Rehabilitar RLS
ALTER TABLE web_users ENABLE ROW LEVEL SECURITY;

-- 6. Verificar políticas creadas
SELECT schemaname, tablename, policyname, permissive, roles, cmd, qual 
FROM pg_policies 
WHERE tablename = 'web_users';

-- 7. Probar inserción (debería funcionar ahora)
INSERT INTO web_users (name, email, password, role) 
VALUES ('Test Usuario', 'test@iot-system.com', '\$2b\$12\$oCXhLZt/S0yGYJdW1xfM2uvvlV5n8iqaeC6PSa5FMZK7CTw4EErlK', 'user')
ON CONFLICT (email) DO NOTHING;

-- 8. Verificar que el usuario fue insertado
SELECT id, name, email, role, created_at FROM web_users WHERE email = 'test@iot-system.com';

-- 9. Limpiar usuario de prueba
DELETE FROM web_users WHERE email = 'test@iot-system.com';

-- Mensaje final
SELECT '✅ RLS corregido - Registro de usuarios habilitado' as status;
