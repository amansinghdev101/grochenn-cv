/*
 * ============================================
 * ESP32 TRIGGER SYSTEM with INMP441 I2S Microphone
 * ============================================
 * 
 * HARDWARE CONNECTIONS:
 * - IR Sensor (Digital) → GPIO 2
 * - INMP441 I2S Microphone:
 *     WS (Word Select)  → GPIO 25
 *     SCK (Serial Clock)→ GPIO 26
 *     SD (Serial Data)  → GPIO 33
 *     VDD              → 3.3V
 *     GND              → GND
 *     L/R              → GND (Left channel)
 * 
 * SERIAL COMMANDS SENT TO PC:
 * - "c" → Camera detection trigger
 * - "v" → Voice detection trigger
 * 
 * PORT: COM21 @ 115200 baud
 */

#include <driver/i2s.h>

// ============================================
// PIN DEFINITIONS
// ============================================
const int IR_SENSOR_PIN = 2;
const int LED_PIN = LED_BUILTIN;

// I2S Microphone Pins (INMP441)
const int I2S_WS = 25;    // Word Select (LRCLK)
const int I2S_SCK = 26;   // Serial Clock (BCLK)
const int I2S_SD = 33;    // Serial Data (DIN)

// ============================================
// CONFIGURATION
// ============================================
const long BAUD_RATE = 115200;

// Thresholds (ADJUST based on calibration!)
const int VOICE_THRESHOLD = 1000;  // Voice detection threshold
const unsigned long DEBOUNCE_TIME = 500;  // 500ms debounce

// Timing
unsigned long lastIRTrigger = 0;
unsigned long lastVoiceTrigger = 0;

// I2S Configuration
const i2s_port_t I2S_PORT = I2S_NUM_0;


// ============================================
// SETUP (Runs once on startup)
// ============================================
void setup() {
  // Initialize serial communication
  Serial.begin(BAUD_RATE);
  while (!Serial) {
    delay(10);
  }
  
  // Configure pins
  pinMode(IR_SENSOR_PIN, INPUT);
  pinMode(LED_PIN, OUTPUT);
  
  // Setup I2S microphone
  setupI2S();
  
  // Startup LED blink (visual confirmation)
  for (int i = 0; i < 3; i++) {
    digitalWrite(LED_PIN, HIGH);
    delay(200);
    digitalWrite(LED_PIN, LOW);
    delay(200);
  }
  
  // Startup message
  Serial.println("========================================");
  Serial.println("ESP32 TRIGGER SYSTEM - INMP441 VERSION");
  Serial.println("========================================");
  Serial.println("Hardware:");
  Serial.println("  IR Sensor: GPIO 2");
  Serial.println("  INMP441 I2S Microphone:");
  Serial.println("    WS  (Word Select):  GPIO 25");
  Serial.println("    SCK (Serial Clock): GPIO 26");
  Serial.println("    SD  (Serial Data):  GPIO 33");
  Serial.println("    L/R : GND (Left channel)");
  Serial.println("");
  Serial.println("Commands sent to PC:");
  Serial.println("  'c' = Camera trigger");
  Serial.println("  'v' = Voice trigger");
  Serial.println("========================================");
  Serial.println("");
}


// ============================================
// I2S MICROPHONE SETUP
// ============================================
void setupI2S() {
  // I2S configuration
  const i2s_config_t i2s_config = {
    .mode = (i2s_mode_t)(I2S_MODE_MASTER | I2S_MODE_RX),
    .sample_rate = 16000,  // 16kHz sample rate (good for voice)
    .bits_per_sample = I2S_BITS_PER_SAMPLE_32BIT,
    .channel_format = I2S_CHANNEL_FMT_ONLY_LEFT,  // Left channel only
    .communication_format = I2S_COMM_FORMAT_I2S,
    .intr_alloc_flags = ESP_INTR_FLAG_LEVEL1,
    .dma_buf_count = 4,
    .dma_buf_len = 1024,
    .use_apll = false,
    .tx_desc_auto_clear = false,
    .fixed_mclk = 0
  };
  
  // Pin configuration
  const i2s_pin_config_t pin_config = {
    .bck_io_num = I2S_SCK,              // Serial Clock
    .ws_io_num = I2S_WS,                // Word Select
    .data_out_num = I2S_PIN_NO_CHANGE,  // Not used
    .data_in_num = I2S_SD               // Serial Data In
  };
  
  // Install and start I2S driver
  esp_err_t err = i2s_driver_install(I2S_PORT, &i2s_config, 0, NULL);
  if (err != ESP_OK) {
    Serial.print("[ERROR] I2S driver install failed: ");
    Serial.println(err);
    return;
  }
  
  err = i2s_set_pin(I2S_PORT, &pin_config);
  if (err != ESP_OK) {
    Serial.print("[ERROR] I2S pin config failed: ");
    Serial.println(err);
    return;
  }
  
  // Clear DMA buffer
  i2s_zero_dma_buffer(I2S_PORT);
  
  Serial.println("[I2S] ✓ Microphone initialized successfully");
}


// ============================================
// MAIN LOOP (Runs continuously)
// ============================================
void loop() {
  // Check IR sensor for object detection
  checkIRSensor();
  
  // Check I2S microphone for voice activity
  checkVoiceActivityI2S();
  
  // Small delay for stability
  delay(10);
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
      
      // *** SEND CAMERA TRIGGER TO PC ***
      Serial.println("c");
      
      // Visual feedback (single blink)
      digitalWrite(LED_PIN, HIGH);
      delay(100);
      digitalWrite(LED_PIN, LOW);
      
      // Update last trigger time
      lastIRTrigger = currentTime;
      
      // Debug info
      Serial.println("[DEBUG] IR detected - Camera trigger sent");
    }
  }
}


// ============================================
// VOICE ACTIVITY DETECTION (I2S)
// ============================================
void checkVoiceActivityI2S() {
  const int BUFFER_SIZE = 512;
  int32_t samples[BUFFER_SIZE];
  size_t bytes_read = 0;
  
  // Read audio data from I2S microphone
  i2s_read(I2S_PORT, &samples, sizeof(samples), &bytes_read, 100 / portTICK_PERIOD_MS);
  
  if (bytes_read == 0) {
    return;  // No data available
  }
  
  int samples_read = bytes_read / sizeof(int32_t);
  
  // Calculate audio amplitude
  int64_t sum = 0;
  int32_t peak = 0;
  int32_t minVal = 2147483647;
  
  for (int i = 0; i < samples_read; i++) {
    // Scale down from 32-bit to 18-bit (INMP441 is 24-bit, but we use upper bits)
    int32_t sample = samples[i] >> 14;
    
    sum += abs(sample);
    
    if (sample > peak) peak = sample;
    if (sample < minVal) minVal = sample;
  }
  
  // Calculate average and amplitude
  int32_t average = sum / samples_read;
  int32_t amplitude = peak - minVal;  // Peak-to-peak amplitude
  
  // Voice detected (amplitude above threshold)
  if (amplitude > VOICE_THRESHOLD) {
    unsigned long currentTime = millis();
    
    // Check debounce time
    if (currentTime - lastVoiceTrigger > DEBOUNCE_TIME) {
      
      // *** SEND VOICE TRIGGER TO PC ***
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
      
      // Debug info
      Serial.print("[DEBUG] Voice detected - Amplitude: ");
      Serial.print(amplitude);
      Serial.print(", Average: ");
      Serial.println(average);
    }
  }
}


// ============================================
// OPTIONAL: CALIBRATION FUNCTION
// Run this to find the right VOICE_THRESHOLD
// ============================================
void calibrateI2S() {
  Serial.println("");
  Serial.println("=== I2S MICROPHONE CALIBRATION ===");
  Serial.println("Stay quiet for 5 seconds...");
  Serial.println("");
  
  const int BUFFER_SIZE = 512;
  int32_t samples[BUFFER_SIZE];
  size_t bytes_read;
  
  int32_t maxAmplitude = 0;
  int32_t minAmplitude = 2147483647;
  int64_t sumAmplitude = 0;
  int count = 0;
  
  unsigned long startTime = millis();
  
  // Collect samples for 5 seconds
  while (millis() - startTime < 5000) {
    i2s_read(I2S_PORT, &samples, sizeof(samples), &bytes_read, portMAX_DELAY);
    
    int samples_read = bytes_read / sizeof(int32_t);
    
    for (int i = 0; i < samples_read; i++) {
      int32_t sample = samples[i] >> 14;
      
      sumAmplitude += abs(sample);
      if (sample > maxAmplitude) maxAmplitude = sample;
      if (sample < minAmplitude) minAmplitude = sample;
      count++;
    }
    
    // Progress indicator
    if ((millis() - startTime) % 1000 < 50) {
      Serial.print(".");
    }
  }
  
  int32_t avgAmplitude = sumAmplitude / count;
  int32_t peakToPeak = maxAmplitude - minAmplitude;
  
  Serial.println("");
  Serial.println("");
  Serial.println("=== CALIBRATION RESULTS ===");
  Serial.print("  Average amplitude: ");
  Serial.println(avgAmplitude);
  Serial.print("  Peak-to-peak: ");
  Serial.println(peakToPeak);
  Serial.print("  Max value: ");
  Serial.println(maxAmplitude);
  Serial.print("  Min value: ");
  Serial.println(minAmplitude);
  Serial.println("");
  Serial.print("  RECOMMENDED VOICE_THRESHOLD: ");
  Serial.println(peakToPeak + 300);  // Add margin
  Serial.println("===========================");
  Serial.println("");
}


// ============================================
// OPTIONAL: SERIAL COMMAND HANDLER
// Receive commands from Python (future use)
// ============================================
void handleSerialCommands() {
  if (Serial.available() > 0) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    cmd.toLowerCase();
    
    if (cmd == "status") {
      // Send status report
      Serial.println("=== ESP32 STATUS ===");
      Serial.print("IR Sensor: ");
      Serial.println(digitalRead(IR_SENSOR_PIN) ? "TRIGGERED" : "IDLE");
      Serial.println("I2S Mic: Active");
      Serial.println("===================");
      
    } else if (cmd == "calibrate") {
      // Run I2S calibration
      calibrateI2S();
      
    } else if (cmd == "test") {
      // Send test triggers
      Serial.println("[TEST] Sending test commands...");
      Serial.println("c");
      delay(1000);
      Serial.println("v");
      delay(1000);
      Serial.println("[TEST] Complete!");
      
    } else if (cmd == "help") {
      Serial.println("Available commands:");
      Serial.println("  status    - Show sensor status");
      Serial.println("  calibrate - Calibrate I2S microphone");
      Serial.println("  test      - Send test triggers");
      Serial.println("  help      - Show this message");
    }
  }
}

