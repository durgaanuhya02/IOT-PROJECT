#include <DHT.h>

#define DHTPIN 2
#define DHTTYPE DHT11
#define SOIL_PIN A0
#define RELAY_PIN 7

DHT dht(DHTPIN, DHTTYPE);

const int dryValue = 1023;
const int wetValue = 350;
const int dryThreshold = 35;

void setup() {
  Serial.begin(9600);
  dht.begin();
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, HIGH);
}

void loop() {
  float temperature = dht.readTemperature();
  float humidity = dht.readHumidity();
  int soilValue = analogRead(SOIL_PIN);
  int moisturePercent = map(soilValue, dryValue, wetValue, 0, 100);
  moisturePercent = constrain(moisturePercent, 0, 100);

  Serial.print("Soil Moisture: ");
  Serial.print(soilValue);
  Serial.print(" | Temperature: ");
  Serial.print(temperature, 2);
  Serial.print(" °C | Humidity: ");
  Serial.print(humidity, 2);
  Serial.println(" %");

  if (moisturePercent < dryThreshold) {
    digitalWrite(RELAY_PIN, LOW);
    Serial.println("Soil is dry! Water pump is ON.");
  } else {
    digitalWrite(RELAY_PIN, HIGH);
    Serial.println("Soil is wet! Water pump is OFF.");
  }

  delay(3000);
}