from flask import Flask, render_template
import sqlite3

app = Flask(__name__)

@app.route('/')
def index():
    try:
        conn = sqlite3.connect('sensor_data.db')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT soil_moisture, temperature, humidity, timestamp 
            FROM data 
            ORDER BY timestamp DESC 
            LIMIT 10
        ''')
        data = cursor.fetchall()
        conn.close()
        return render_template('dashboard.html', data=data)
    except Exception as e:
        print(f"Error: {e}")
        return "Error loading data", 500

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)