import time
import board
import busio
import adafruit_bmp280
import paho.mqtt.client as mqtt

# ================= Sensor Initialization =================
i2c = busio.I2C(board.SCL, board.SDA)
bmp280 = adafruit_bmp280.Adafruit_BMP280_I2C(i2c, address=0x76)
bmp280.sea_level_pressure = 945.0

# ================= MQTT Initialization =================
# Connect to local Mosquitto broker (127.0.0.1)
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.connect("127.0.0.1", 1883, 60)
client.loop_start()

print("Starting data send to Home Assistant...")

# ================= Main Loop =================
try:
    while True:
        # Read and round values to 2 decimal places
        temp = round(bmp280.temperature, 2)
        press = round(bmp280.pressure, 2)

        # Publish to Home Assistant topics
        client.publish("homeassistant/sensor/cluster_case/temperature", temp)
        client.publish("homeassistant/sensor/cluster_case/pressure", press)

        # Print to console for monitoring
        print(f"📡 Sent -> Temp: {temp} °C | Pressure: {press} hPa")
        
        # Pause for 10 seconds before next read
        time.sleep(10)

except KeyboardInterrupt:
    print("\nStopping...")
    client.loop_stop()
    client.disconnect()