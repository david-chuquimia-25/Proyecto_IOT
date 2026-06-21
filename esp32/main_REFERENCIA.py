# ============================================================
# main.py - Proyecto IoT Casa Inteligente con ESP32
# ============================================================
#
# Componentes:
#   - Sensor MQ-2 de gas
#   - Sensor de lluvia/agua
#   - Potenciómetro
#   - LED rojo de alerta
#   - Buzzer de alerta
#   - Botón / timbre
#   - RFID RC522 para control de acceso
#   - Envío de datos a Supabase
#
# Pines:
#   MQ-2 AO              -> GPIO34
#   Sensor lluvia AO     -> GPIO32
#   Potenciómetro        -> GPIO35
#   LED gas              -> GPIO22
#   Buzzer gas/timbre    -> GPIO27
#   Botón                -> GPIO25
#
# Botón:
#   GPIO25 -> botón -> 3.3V
#   Se usa Pin.PULL_DOWN
#   Sin presionar = 0
#   Presionado    = 1
#
# RFID RC522:
#   SDA / SS             -> GPIO5
#   SCK                  -> GPIO18
#   MOSI                 -> GPIO23
#   MISO                 -> GPIO19
#   RST                  -> GPIO16
#   VCC                  -> 3.3V
#   GND                  -> GND
#
# ============================================================

import network
import urequests
import time
import machine
import gc

from machine import ADC, Pin
from mfrc522 import MFRC522


# ============================================================
# CONFIGURACIÓN GENERAL
# ============================================================

machine.freq(160000000)

DEVICE_ID = "esp32_001"
SEND_INTERVAL = 10

MAX_FALLOS = 5
FALLOS = 0


# ============================================================
# WIFI
# ============================================================

WIFI_NETWORKS = [
    ("AXS_2.4G_SXkUj6", "552wjcUK"),
    ("UCB", ""),
    ("David", "987654321ju"),
]


# ============================================================
# SUPABASE
# ============================================================

SUPABASE_URL = "https://vgcvsjkjpvcydrutghvq.supabase.co"

SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InZnY3ZzamtqcHZjeWRydXRnaHZxIiwicm9sZSI6ImFub24iLCJpYXQiOjE3Nzc0MzIzNzUsImV4cCI6MjA5MzAwODM3NX0.jLpAognho2zpdvSbzjBUSqAGTl7Lju35joHglzdmsN4"

TABLA = "sensor_data"
ENDPOINT = f"{SUPABASE_URL}/rest/v1/{TABLA}"

HEADERS = {
    "apikey": SUPABASE_ANON_KEY,
    "Authorization": f"Bearer {SUPABASE_ANON_KEY}",
    "Content-Type": "application/json"
}


# ============================================================
# SENSORES ANALÓGICOS
# ============================================================

# MQ-2 gas en GPIO34
gas_pin = ADC(Pin(34))
gas_pin.atten(ADC.ATTN_11DB)
gas_pin.width(ADC.WIDTH_12BIT)

# Sensor lluvia/agua en GPIO32
lluvia_pin = ADC(Pin(32))
lluvia_pin.atten(ADC.ATTN_11DB)
lluvia_pin.width(ADC.WIDTH_12BIT)

# Potenciómetro en GPIO35
pot_pin = ADC(Pin(35))
pot_pin.atten(ADC.ATTN_11DB)
pot_pin.width(ADC.WIDTH_12BIT)


# ============================================================
# ACTUADORES
# ============================================================

led_pin = Pin(22, Pin.OUT)
buzzer_pin = Pin(27, Pin.OUT)

led_pin.value(0)
buzzer_pin.value(0)


# ============================================================
# BOTÓN / TIMBRE
# ============================================================
# Conexión real que ya te funcionó:
# GPIO25 -> botón -> 3.3V
# Sin presionar = 0
# Presionado = 1

boton_pin = Pin(25, Pin.IN, Pin.PULL_DOWN)

BOTON_ULTIMO_ESTADO = 0
BOTON_ULTIMO_TIEMPO = 0
BOTON_DEBOUNCE_MS = 250


# ============================================================
# RFID RC522
# ============================================================
# Esta es la misma forma que te funcionó en la prueba pequeña.

lector_rfid = MFRC522(
    sck=18,
    mosi=23,
    miso=19,
    rst=16,
    cs=5
)

UID_AUTORIZADO = "A2348151"


# ============================================================
# UMBRALES
# ============================================================

UMBRAL_LLUVIA = 400
UMBRAL_GAS = 3800

BEEP_REPETICIONES = 3
BEEP_ON = 0.15
BEEP_OFF = 0.15

TIMBRE_DURACION = 0.25


# ============================================================
# WIFI
# ============================================================

def conectar_wifi():
    sta = network.WLAN(network.STA_IF)
    sta.active(True)

    if sta.isconnected():
        ip = sta.ifconfig()[0]
        print(f"✅ WiFi ya conectado - IP: {ip}")
        return True

    print("Escaneando redes...")

    try:
        redes_disponibles = [red[0].decode() for red in sta.scan()]
        print("Redes encontradas:", redes_disponibles)
    except Exception as e:
        print("❌ Error al escanear redes:", e)
        redes_disponibles = []

    for ssid, password in WIFI_NETWORKS:
        if redes_disponibles and ssid not in redes_disponibles:
            print(f"'{ssid}' no está disponible, saltando...")
            continue

        print(f"Intentando conectar a '{ssid}'...")

        try:
            sta.disconnect()
            time.sleep(1)
            sta.connect(ssid, password)

            for _ in range(15):
                if sta.isconnected():
                    ip = sta.ifconfig()[0]
                    print(f"✅ Conectado a {ssid} - IP: {ip}")
                    return True

                time.sleep(1)

            print(f"Falló conexión a '{ssid}'")

        except Exception as e:
            print(f"❌ Error conectando a '{ssid}':", e)

    print("❌ No se pudo conectar a ninguna red WiFi")
    return False


def wifi_conectado():
    sta = network.WLAN(network.STA_IF)
    return sta.isconnected()


# ============================================================
# LECTURA DE SENSORES
# ============================================================

def leer_gas():
    return gas_pin.read()


def leer_lluvia_raw():
    return lluvia_pin.read()


def leer_lluvia_detectada(lluvia_raw):
    return lluvia_raw < UMBRAL_LLUVIA


def leer_pot():
    return pot_pin.read()


def leer_boton():
    return boton_pin.value()


# ============================================================
# LED, BUZZER Y BOTÓN
# ============================================================

def apagar_alertas():
    led_pin.value(0)
    buzzer_pin.value(0)


def alerta_visual_sonora():
    for _ in range(BEEP_REPETICIONES):
        led_pin.value(1)
        buzzer_pin.value(1)
        time.sleep(BEEP_ON)

        led_pin.value(0)
        buzzer_pin.value(0)
        time.sleep(BEEP_OFF)


def controlar_alerta_gas(gas_value):
    alerta = gas_value > UMBRAL_GAS

    if alerta:
        alerta_visual_sonora()
    else:
        apagar_alertas()

    return alerta


def sonar_timbre():
    """
    Sonido corto cuando se presiona el botón.
    Usa el mismo buzzer del GPIO27.
    """
    buzzer_pin.value(1)
    time.sleep(TIMBRE_DURACION)
    buzzer_pin.value(0)


def revisar_boton():
    """
    Revisa el botón con debounce.
    Devuelve True solo cuando detecta una pulsación nueva.
    """
    global BOTON_ULTIMO_ESTADO, BOTON_ULTIMO_TIEMPO

    estado_actual = leer_boton()
    ahora = time.ticks_ms()

    if estado_actual == 1 and BOTON_ULTIMO_ESTADO == 0:
        if time.ticks_diff(ahora, BOTON_ULTIMO_TIEMPO) > BOTON_DEBOUNCE_MS:
            BOTON_ULTIMO_TIEMPO = ahora
            BOTON_ULTIMO_ESTADO = estado_actual
            print("🔔 Botón presionado | Timbre activado")
            sonar_timbre()
            return True

    BOTON_ULTIMO_ESTADO = estado_actual
    return False


def esperar_con_boton(segundos):
    """
    Espera varios segundos, pero sigue revisando el botón.
    Así el botón responde aunque el ciclo principal tarde 10 segundos.
    """
    inicio = time.time()

    while time.time() - inicio < segundos:
        revisar_boton()
        time.sleep(0.05)


# ============================================================
# RFID - MISMA LÓGICA QUE TU CÓDIGO FUNCIONAL
# ============================================================

def verificar_rfid_version():
    try:
        version = lector_rfid._rreg(0x37)
        return version
    except Exception as e:
        print("❌ Error leyendo VersionReg:", e)
        return 0x00


def leer_rfid_una_vez():
    try:
        stat, tag_type = lector_rfid.request(lector_rfid.REQIDL)

        if stat == lector_rfid.OK:
            stat, uid = lector_rfid.anticoll()

            if stat == lector_rfid.OK:
                uid_texto = "{:02X}{:02X}{:02X}{:02X}".format(
                    uid[0], uid[1], uid[2], uid[3]
                )

                acceso_permitido = uid_texto == UID_AUTORIZADO

                if acceso_permitido:
                    print("🔓 RFID detectado:", uid_texto, "| Acceso permitido")
                else:
                    print("⛔ RFID detectado:", uid_texto, "| Acceso denegado")

                return uid_texto, acceso_permitido

    except Exception as e:
        print("❌ Error leyendo RFID:", e)

    return None, False


def leer_rfid_durante(tiempo_segundos=2):
    inicio = time.time()

    while time.time() - inicio < tiempo_segundos:
        revisar_boton()

        uid, acceso = leer_rfid_una_vez()

        if uid is not None:
            return uid, acceso

        time.sleep(0.2)

    return None, False


# ============================================================
# ENVÍO A SUPABASE
# ============================================================

def enviar_datos(gas, lluvia, pot, boton=0):
    global FALLOS

    payload = {
        "gas_value": gas,
        "rain_detected": lluvia,
        "pot_value": pot,
        "button_pressed": boton,
        "device_id": DEVICE_ID
    }

    try:
        r = urequests.post(
            ENDPOINT,
            json=payload,
            headers=HEADERS,
            timeout=5
        )

        status = r.status_code
        print(f"📤 {status}  gas:{gas} lluvia:{lluvia} pot:{pot}")

        exito = status in (200, 201, 204)
        r.close()

        if exito:
            FALLOS = 0
        else:
            FALLOS += 1
            print("⚠️ Error de Supabase. Código:", status)

        return exito

    except Exception as e:
        print("❌ Error enviando a Supabase:", e)
        FALLOS += 1
        return False


# ============================================================
# CONFIGURACIÓN EN CONSOLA
# ============================================================

def imprimir_configuracion():
    print("🚀 Sistema IoT Casa Inteligente iniciado")
    print(f"   Device ID      = {DEVICE_ID}")
    print(f"   Tabla Supabase = {TABLA}")
    print("")
    print("   Sensores:")
    print("   MQ-2 Gas       = GPIO34")
    print("   Lluvia/Agua    = GPIO32")
    print("   Potenciómetro  = GPIO35")
    print("")
    print("   Actuadores:")
    print("   LED gas        = GPIO22")
    print("   Buzzer         = GPIO27")
    print("   Botón/Timbre   = GPIO25")
    print("")
    print("   Botón:")
    print("   GPIO25 -> botón -> 3.3V")
    print("   Sin presionar  = 0")
    print("   Presionado     = 1")
    print("")
    print("   RFID RC522:")
    print("   SDA / SS       = GPIO5")
    print("   SCK            = GPIO18")
    print("   MOSI           = GPIO23")
    print("   MISO           = GPIO19")
    print("   RST            = GPIO16")
    print("   VCC            = 3.3V")
    print("   GND            = GND")
    print("")
    print(f"   UID autorizado = {UID_AUTORIZADO}")
    print(f"   Umbral lluvia  = {UMBRAL_LLUVIA}")
    print(f"   Umbral gas     = {UMBRAL_GAS}")
    print("")


# ============================================================
# BUCLE PRINCIPAL
# ============================================================

def main():
    global FALLOS

    time.sleep(2)
    apagar_alertas()

    if not conectar_wifi():
        print("No se pudo establecer WiFi. Reiniciando en 10 segundos...")
        time.sleep(10)
        machine.reset()

    imprimir_configuracion()

    version_rfid = verificar_rfid_version()
    print("🔎 Verificación RFID inicial:", hex(version_rfid))

    if version_rfid in (0x91, 0x92):
        print("✅ RC522 comunicado correctamente")
    else:
        print("⚠️ RC522 no responde correctamente.")
        print("   Si el código pequeño funciona, revisa que este main.py use cs=5.")

    envios_ok = 0

    while True:
        try:
            revisar_boton()

            if not wifi_conectado():
                print("⚠️ WiFi perdido, intentando reconectar...")

                if not conectar_wifi():
                    print("No se pudo reconectar. Reiniciando...")
                    apagar_alertas()
                    time.sleep(5)
                    machine.reset()

            # Lecturas de sensores
            gas = leer_gas()
            lluvia_raw = leer_lluvia_raw()
            lluvia = leer_lluvia_detectada(lluvia_raw)
            pot = leer_pot()
            boton_estado = leer_boton()

            # Alarma gas
            alerta_gas = controlar_alerta_gas(gas)

            # RFID funcional
            uid_detectado, acceso_permitido = leer_rfid_durante(2)

            print(
                f"📊 MQ:{gas} | "
                f"GasAlerta:{alerta_gas} | "
                f"LluviaRaw:{lluvia_raw} | "
                f"Lluvia:{lluvia} | "
                f"Pot:{pot} | "
                f"Boton:{boton_estado} | "
                f"LED:{'Blink' if alerta_gas else False} | "
                f"Buzzer:{'Beep' if alerta_gas else False} | "
                f"RFID:{uid_detectado if uid_detectado else 'Sin tarjeta'} | "
                f"Acceso:{acceso_permitido}"
            )

            enviar_datos(gas, lluvia, pot, boton_estado)

            if FALLOS >= MAX_FALLOS:
                print("⚠️ Demasiados fallos de envío. Reiniciando...")
                apagar_alertas()
                time.sleep(2)
                machine.reset()

            envios_ok += 1

            if envios_ok % 10 == 0:
                gc.collect()
                print("🧹 Memoria liberada")

            esperar_con_boton(SEND_INTERVAL)

        except KeyboardInterrupt:
            print("Programa detenido manualmente.")
            apagar_alertas()
            break

        except Exception as e:
            print("❌ Error grave en bucle principal:", e)
            apagar_alertas()
            time.sleep(5)
            machine.reset()


# ============================================================
# INICIO
# ============================================================

if __name__ == "__main__":
    main()

