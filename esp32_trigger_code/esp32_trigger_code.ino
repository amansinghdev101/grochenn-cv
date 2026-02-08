/*
 * ============================================
 * ESP32 TRIGGER SYSTEM for GROCHENN
 * ============================================
 * 
 * HARDWARE CONNECTIONS:
 * - IR Sensor (Digital) → GPIO 2
 * - MEMS Microphone (Analog) → GPIO 34
 * - Built-in LED → Status indicator
 * 
 * SERIAL COMMANDS SENT TO PC:
 * - "c" or "Capture" → Camera detection trigger
 * - "v" or "Voice"   → Voice detection trigger
 * 
 * SERIAL PORT: COM21 (jo tumne config mein set kiya)
 * BAUD RATE: 115200
 */

// ============================================
// PIN DEFINITIONS
// ============================================
const int IR_SENSOR_PIN = 2;      // IR sensor input (digital)
const int MIC_PIN = 34;            // MEMS microphone (analog ADC)
const int LED_PIN = LED_BUILTIN;   // Status LED (GPIO 2 on most ESP32)

// ============================================
// CONFIGURATION
// ============================================
const long BAUD_RATE = 115200;     // Must match config.yaml

// Threshold values (ADJUST THESE based on your sensors!)
const int VOICE_THRESHOLD = 2000;  // Mic amplitude threshold
const int NOISE_SAMPLES = 10;      // Samples to average

// Debounce timing (prevent multiple triggers)
const unsigned long DEBOUNCE_TIME = 500;  // 500ms between triggers
unsigned long lastIRTrigger = 0;
unsigned long lastVoiceTrigger = 0;


// ============================================
// SETUP (Runs once on startup)
// ============================================
void setup() {
  // Initialize serial communication
  Serial.begin(BAUD_RATE);
  while (!Serial) {
    delay(10);  // Wait for serial to be ready
  }
  
  // Configure pins
  pinMode(IR_SENSOR_PIN, INPUT);
  pinMode(MIC_PIN, INPUT);
  pinMode(LED_PIN, OUTPUT);
  
  // Startup LED blink (visual confirmation)
  for (int i = 0; i < 3; i++) {
    digitalWrite(LED_PIN, HIGH);
    delay(200);
    digitalWrite(LED_PIN, LOW);
    delay(200);
  }
  
  // Startup message
  Serial.println("========================================");
  Serial.println("ESP32 TRIGGER SYSTEM - READY!");
  Serial.println("========================================");
  Serial.println("Hardware:");
  Serial.println("  IR Sensor: GPIO 2");
  Serial.println("  MEMS Mic:  GPIO 34");
  Serial.println("");
  Serial.println("Commands sent to PC:");
  Serial.println("  'c' = Camera trigger");
  Serial.println("  'v' = Voice trigger");
  Serial.println("========================================");
  Serial.println("");
}


// ============================================
// MAIN LOOP (Runs continuously)
// ============================================
void loop() {
  // Check IR sensor for object/product detection
  checkIRSensor();
  
  // Check MEMS mic for voice activity
  checkVoiceActivity();
  
  // Small delay for stability
  delay(50);
}


// ============================================
// IR SENSOR CHECK
// ============================================
void checkIRSensor() {
  int irState = digitalRead(IR_SENSOR_PIN);
  unsigned long currentTime = millis();
  
  // IR sensor triggered (object detected)
  if (irState == HIGH) {
    // Check debounce time
    if (currentTime - lastIRTrigger > DEBOUNCE_TIME) {
      
      // *** SEND COMMAND TO PC ***
      Serial.println("c");  // ← THIS IS THE CAMERA TRIGGER!
      
      // Visual feedback (LED blink once)
      digitalWrite(LED_PIN, HIGH);
      delay(100);
      digitalWrite(LED_PIN, LOW);
      
      // Update last trigger time
      lastIRTrigger = currentTime;
      
      // Debug info (optional - can be removed)
      Serial.println("[DEBUG] IR detected - Camera trigger sent");
    }
  }
}


// ============================================
// VOICE ACTIVITY DETECTION
// ============================================
void checkVoiceActivity() {
  unsigned long currentTime = millis();
  
  // Read multiple samples and calculate amplitude
  long sum = 0;
  int peak = 0;
  
  for (int i = 0; i < NOISE_SAMPLES; i++) {
    int sample = analogRead(MIC_PIN);
    sum += sample;
    if (sample > peak) {
      peak = sample;
    }
    delayMicroseconds(100);
  }
  
  int average = sum / NOISE_SAMPLES;
  int amplitude = peak - average;  // Peak-to-average amplitude
  
  // Voice detected (amplitude above threshold)
  if (amplitude > VOICE_THRESHOLD) {
    // Check debounce time
    if (currentTime - lastVoiceTrigger > DEBOUNCE_TIME) {
      
      // *** SEND COMMAND TO PC ***
      Serial.println("v");  // ← THIS IS THE VOICE TRIGGER!
      
      // Visual feedback (LED double blink)
      digitalWrite(LED_PIN, HIGH);
      delay(100);
      digitalWrite(LED_PIN, LOW);
      delay(100);
      digitalWrite(LED_PIN, HIGH);
      delay(100);
      digitalWrite(LED_PIN, LOW);
      
      // Update last trigger time
      lastVoiceTrigger = currentTime;
      
      // Debug info (optional - can be removed)
      Serial.print("[DEBUG] Voice detected - Amplitude: ");
      Serial.print(amplitude);
      Serial.println(" - Voice trigger sent");
    }
  }
}


// ============================================
// OPTIONAL: CALIBRATION FUNCTION
// Call this to find your sensor thresholds
// ============================================
void calibrateMic() {
  Serial.println("=== MIC CALIBRATION ===");
  Serial.println("Stay quiet for 5 seconds...");
  
  long sum = 0;
  int maxVal = 0;
  const int samples = 500;
  
  for (int i = 0; i < samples; i++) {
    int val = analogRead(MIC_PIN);
    sum += val;
    if (val > maxVal) maxVal = val;
    delay(10);
  }
  
  int ambient = sum / samples;
  
  Serial.println("Results:");
  Serial.print("  Ambient noise level: ");
  Serial.println(ambient);
  Serial.print("  Peak value: ");
  Serial.println(maxVal);
  Serial.print("  Recommended VOICE_THRESHOLD: ");
  Serial.println(ambient + 500);  // Add 500 margin
  Serial.println("======================");
}


// ============================================
// OPTIONAL: TEST FUNCTION
// Send test commands manually
// ============================================
void sendTestCommands() {
  Serial.println("[TEST] Sending camera trigger...");
  Serial.println("c");
  delay(2000);
  
  Serial.println("[TEST] Sending voice trigger...");
  Serial.println("v");
  delay(2000);
  
  Serial.println("[TEST] Complete!");
}


// ============================================
// ADVANCED: Serial Command Handler
// Python can send commands back to ESP32
// ============================================
void handleIncomingSerial() {
  if (Serial.available() > 0) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    cmd.toLowerCase();
    
    if (cmd == "status") {
      // Send status report
      Serial.println("=== ESP32 STATUS ===");
      Serial.print("IR Sensor: ");
      Serial.println(digitalRead(IR_SENSOR_PIN) ? "TRIGGERED" : "IDLE");
      Serial.print("Mic Level: ");
      Serial.println(analogRead(MIC_PIN));
      Serial.println("===================");
      
    } else if (cmd == "calibrate") {
      // Run calibration
      calibrateMic();
      
    } else if (cmd == "test") {
      // Send test commands
      sendTestCommands();
      
    } else if (cmd == "help") {
      Serial.println("Commands:");
      Serial.println("  status    - Show sensor status");
      Serial.println("  calibrate - Calibrate microphone");
      Serial.println("  test      - Send test triggers");
    }
  }
}

