import time
import board
import busio
import adafruit_bmp280
import paho.mqtt.client as mqtt
from gpiozero import OutputDevice

# =============================================================
# 1. HARDWARE CONFIGURATION
# =============================================================
COOLER_PIN_1 = 23  # Primary cooler (warning/alert)
COOLER_PIN_2 = 24  # Secondary cooler (emergency)

cooler_1 = OutputDevice(COOLER_PIN_1, active_high=False, initial_value=False)
cooler_2 = OutputDevice(COOLER_PIN_2, active_high=False, initial_value=False)

ALERT_TEMP = 35.0       # Threshold: activate Cooler 1
CRITICAL_TEMP = 40.0    # Threshold: activate Cooler 2
HYSTERESIS = 2.0        # Safety band: prevents rapid toggling

# =============================================================
# 2. MQTT CONFIGURATION
# =============================================================
BROKER = "127.0.0.1"
PORT = 1883

TOPIC_TEMP = "homeassistant/sensor/cluster_case/temperature"
TOPIC_PRESS = "homeassistant/sensor/cluster_case/pressure"
TOPIC_FAN1_STATE = "homeassistant/switch/cluster_case/fan_1/state"
TOPIC_FAN2_STATE = "homeassistant/switch/cluster_case/fan_2/state"

# =============================================================
# 3. SENSOR INITIALIZATION AND MQTT CONNECTION
# =============================================================
# Initialize BMP280 I2C sensor via Adafruit (compatible with Bookworm)
i2c = busio.I2C(board.SCL, board.SDA)
bmp280 = adafruit_bmp280.Adafruit_BMP280_I2C(i2c, address=0x76)
bmp280.sea_level_pressure = 945.0

# Create MQTT client
try:
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
except AttributeError:
    client = mqtt.Client()

def connect_mqtt():
    while True:
        try:
            client.connect(BROKER, PORT, 60)
            client.loop_start()
            print("✅ Connected to MQTT successfully!", flush=True)
            break
        except Exception as e:
            print(f"⏳ Waiting for Mosquitto to start... Error: {e}", flush=True)
            time.sleep(5)

connect_mqtt()

# =============================================================
# 4. EDGE COMPUTING LOGIC
# =============================================================
def control_coolers(temp):
    previous_c1_state = cooler_1.is_active
    previous_c2_state = cooler_2.is_active

    # 🟡 STAGE 1: ALERT
    if temp >= ALERT_TEMP:
        cooler_1.on()
    elif temp < (ALERT_TEMP - HYSTERESIS):
        cooler_1.off()

    # 🔴 STAGE 2: EMERGENCY
    if temp >= CRITICAL_TEMP:
        cooler_2.on()
    elif temp < (CRITICAL_TEMP - HYSTERESIS):
        cooler_2.off()

    # 📡 PUBLISH MQTT CHANGES
    if cooler_1.is_active != previous_c1_state:
        state = "ON" if cooler_1.is_active else "OFF"
        client.publish(TOPIC_FAN1_STATE, state, retain=True)
        print(f"🔄 Cooler 1 changed to: {state}", flush=True)

    if cooler_2.is_active != previous_c2_state:
        state = "ON" if cooler_2.is_active else "OFF"
        client.publish(TOPIC_FAN2_STATE, state, retain=True)
        print(f"🔄 Cooler 2 changed to: {state}", flush=True)

# =============================================================
# 5. MAIN LOOP
# =============================================================
print("🚀 Starting sensor reading and thermal monitoring...", flush=True)

try:
    while True:
        try:
            # 📊 SENSOR READING (Adafruit)
            temp = round(bmp280.temperature, 2)
            press = round(bmp280.pressure, 2)

            # 📡 PUBLISH METRICS
            client.publish(TOPIC_TEMP, temp)
            client.publish(TOPIC_PRESS, press)
            
            # 🧠 RUN PROTECTION LOGIC
            control_coolers(temp)

            print(f"📡 Sent -> Temp: {temp} °C | Pressure: {press} hPa", flush=True)
            
        except Exception as e:
            print(f"❌ Read error: {e}", flush=True)

        time.sleep(10)
        
except KeyboardInterrupt:
    print("\n⚠️ Stopping service. Turning off coolers for safety...", flush=True)
    cooler_1.off()
    cooler_2.off()
    client.loop_stop()
    client.disconnect()