/*
 * ESP32 Trigger System for GROCHENN
 * 
 * Hardware:
 * - IR Sensor (Digital) → GPIO 2
 * - MEMS Microphone (Analog) → GPIO 34
 * 
 * Sends trigger commands to Python application via Serial
 */

// Pin Definitions
const int IR_SENSOR_PIN = 2;      // IR sensor input (digital)
const int MIC_PIN = 34;            // MEMS microphone input (analog)
const int LED_PIN = LED_BUILTIN;   // Status LED

// Thresholds
const int VOICE_THRESHOLD = 2000;  // Adjust based on your MEMS mic
const int NOISE_SAMPLES = 10;      // Samples to average for noise detection

// Debounce and timing
unsigned long lastIRTrigger = 0;
unsigned long lastVoiceTrigger = 0;
const unsigned long DEBOUNCE_TIME = 500;  // 500ms debounce

// Serial communication
const long BAUD_RATE = 115200;


void setup() {
  // Initialize serial communication
  Serial.begin(BAUD_RATE);
  
  // Pin modes
  pinMode(IR_SENSOR_PIN, INPUT);
  pinMode(MIC_PIN, INPUT);
  pinMode(LED_PIN, OUTPUT);
  
  // Startup blink
  for (int i = 0; i < 3; i++) {
    digitalWrite(LED_PIN, HIGH);
    delay(200);
    digitalWrite(LED_PIN, LOW);
    delay(200);
  }
  
  Serial.println("ESP32 Trigger System Ready!");
  Serial.println("IR Sensor: GPIO 2");
  Serial.println("MEMS Mic: GPIO 34");
  Serial.println("---");
}


void loop() {
  // Check IR sensor for product presence
  checkIRSensor();
  
  // Check MEMS mic for voice activity
  checkVoiceActivity();
  
  delay(50);  // Small delay for stability
}


/**
 * Check IR sensor and trigger camera detection
 */
void checkIRSensor() {
  int irState = digitalRead(IR_SENSOR_PIN);
  unsigned long currentTime = millis();
  
  // IR sensor triggered (object detected)
  if (irState == HIGH) {
    // Debounce check
    if (currentTime - lastIRTrigger > DEBOUNCE_TIME) {
      // Send camera trigger command
      Serial.println("c");
      
      // Visual feedback
      digitalWrite(LED_PIN, HIGH);
      delay(100);
      digitalWrite(LED_PIN, LOW);
      
      // Update last trigger time
      lastIRTrigger = currentTime;
      
      // Debug (optional - remove in production)
      // Serial.println("[DEBUG] IR triggered - Camera command sent");
    }
  }
}


/**
 * Check MEMS microphone for voice activity
 * Uses simple threshold detection
 * For better results, use FFT or voice activity detection (VAD)
 */
void checkVoiceActivity() {
  unsigned long currentTime = millis();
  
  // Read multiple samples and average (noise reduction)
  long sum = 0;
  int peak = 0;
  
  for (int i = 0; i < NOISE_SAMPLES; i++) {
    int sample = analogRead(MIC_PIN);
    sum += sample;
    if (sample > peak) peak = sample;
    delayMicroseconds(100);
  }
  
  int average = sum / NOISE_SAMPLES;
  int amplitude = peak - average;  // Peak-to-average amplitude
  
  // Voice detected (amplitude above threshold)
  if (amplitude > VOICE_THRESHOLD) {
    // Debounce check
    if (currentTime - lastVoiceTrigger > DEBOUNCE_TIME) {
      // Send voice trigger command
      Serial.println("v");
      
      // Visual feedback (double blink)
      digitalWrite(LED_PIN, HIGH);
      delay(100);
      digitalWrite(LED_PIN, LOW);
      delay(100);
      digitalWrite(LED_PIN, HIGH);
      delay(100);
      digitalWrite(LED_PIN, LOW);
      
      // Update last trigger time
      lastVoiceTrigger = currentTime;
      
      // Debug (optional - remove in production)
      // Serial.print("[DEBUG] Voice detected - Amplitude: ");
      // Serial.println(amplitude);
    }
  }
}


/**
 * Alternative: Advanced Voice Activity Detection (VAD)
 * Uncomment and use this for better voice detection
 */
/*
void checkVoiceActivityAdvanced() {
  const int WINDOW_SIZE = 50;
  const int VOICE_MIN_DURATION = 200;  // ms
  
  static int voiceCounter = 0;
  unsigned long currentTime = millis();
  
  // Read audio samples
  int maxVal = 0;
  int minVal = 4095;
  
  for (int i = 0; i < WINDOW_SIZE; i++) {
    int sample = analogRead(MIC_PIN);
    if (sample > maxVal) maxVal = sample;
    if (sample < minVal) minVal = sample;
    delayMicroseconds(100);
  }
  
  int amplitude = maxVal - minVal;
  
  // Voice activity detected
  if (amplitude > VOICE_THRESHOLD) {
    voiceCounter++;
  } else {
    voiceCounter = 0;
  }
  
  // Sustained voice detected
  if (voiceCounter >= (VOICE_MIN_DURATION / (WINDOW_SIZE / 10))) {
    if (currentTime - lastVoiceTrigger > DEBOUNCE_TIME) {
      Serial.println("v");
      lastVoiceTrigger = currentTime;
      voiceCounter = 0;
    }
  }
}
*/


/**
 * Serial Command Handler (Optional)
 * Allows Python to send commands back to ESP32
 */
void handleSerialCommands() {
  if (Serial.available() > 0) {
    String command = Serial.readStringUntil('\n');
    command.trim();
    command.toLowerCase();
    
    if (command == "status") {
      // Send status information
      Serial.println("ESP32 Status: OK");
      Serial.print("IR Sensor: ");
      Serial.println(digitalRead(IR_SENSOR_PIN) ? "TRIGGERED" : "IDLE");
      Serial.print("Mic Level: ");
      Serial.println(analogRead(MIC_PIN));
      
    } else if (command == "calibrate") {
      // Calibration routine
      Serial.println("Starting calibration...");
      calibrateSensors();
      Serial.println("Calibration complete!");
      
    } else if (command == "test") {
      // Test triggers
      Serial.println("Testing triggers...");
      Serial.println("c");  // Camera
      delay(1000);
      Serial.println("v");  // Voice
    }
  }
}


/**
 * Calibrate sensors (find ambient levels)
 */
void calibrateSensors() {
  Serial.println("Calibrating... Stay quiet!");
  
  long sum = 0;
  const int samples = 100;
  
  for (int i = 0; i < samples; i++) {
    sum += analogRead(MIC_PIN);
    delay(10);
  }
  
  int ambient = sum / samples;
  Serial.print("Ambient noise level: ");
  Serial.println(ambient);
  Serial.print("Recommended threshold: ");
  Serial.println(ambient + 500);  // Add margin
}


/**
 * Power Saving Mode (Optional)
 * Use deep sleep between triggers to save power
 */
/*
#include <esp_sleep.h>

void enterDeepSleep(int seconds) {
  Serial.println("Entering deep sleep...");
  esp_sleep_enable_timer_wakeup(seconds * 1000000ULL);
  esp_deep_sleep_start();
}
*/

