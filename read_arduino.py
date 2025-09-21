import serial
import sqlite3
import time
import serial.tools.list_ports
import re

def create_database():
    conn = sqlite3.connect('sensor_data.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            soil_moisture INTEGER,
            temperature REAL,
            humidity REAL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def find_arduino_port():
    ports = list(serial.tools.list_ports.comports())
    print("\nAvailable ports:")
    for port in ports:
        print(f"Port: {port.device}, Description: {port.description}")
        if 'Arduino' in port.description or 'CH340' in port.description or 'USB Serial' in port.description:
            return port.device
    return None

def parse_sensor_data(line):
   
    if "Soil is" in line:
        return None
        
    # Extract values using regex
    pattern = r"Soil Moisture: (\d+) \| Temperature: ([\d.]+) °C \| Humidity: ([\d.]+) %"
    match = re.match(pattern, line)
    
    if match:
        soil_moisture = int(match.group(1))
        temperature = float(match.group(2))
        humidity = float(match.group(3))
        return soil_moisture, temperature, humidity
    return None

def read_data_from_arduino():
    create_database()
    
    while True:
        try:
            port = find_arduino_port()
            if port is None:
                print("\nNo Arduino found. Please connect your Arduino and try again.")
                time.sleep(5)
                continue
                
            print(f"\nTrying to connect to {port}...")
            ser = serial.Serial(port, 9600, timeout=1)
            print(f"Successfully connected to {port}")
            time.sleep(2) 
            
            while True:
                try:
                    line = ser.readline().decode('utf-8').strip()
                    if line:
                        parsed_data = parse_sensor_data(line)
                        if parsed_data:
                            soil_moisture, temperature, humidity = parsed_data
                            conn = sqlite3.connect('sensor_data.db')
                            cursor = conn.cursor()
                            cursor.execute('''
                                INSERT INTO data (soil_moisture, temperature, humidity)
                                VALUES (?, ?, ?)
                            ''', (soil_moisture, temperature, humidity))
                            conn.commit()
                            conn.close()
                            print(f"Data received: Soil Moisture: {soil_moisture}, Temperature: {temperature}°C, Humidity: {humidity}%")
                        else:
                            print(f"Status message: {line}")
                except Exception as e:
                    print(f"Error reading serial data: {e}")
                    break
                
        except serial.SerialException as e:
            print(f"\nCould not open serial port. Error: {e}")
            print("Make sure Arduino is connected and no other program is using the port")
            time.sleep(5)
        except Exception as e:
            print(f"\nUnexpected error: {e}")
            time.sleep(5)

if __name__ == '__main__':
    read_data_from_arduino() 