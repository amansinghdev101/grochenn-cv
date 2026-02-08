/*
 * GROCHENN Rotating Disk Controller - Arduino Code
 * Stepper motor control for automated product capture
 * 
 * Hardware Requirements:
 * - Arduino Uno/Nano/Mega
 * - Stepper motor (28BYJ-48 or NEMA 17)
 * - Motor driver (ULN2003 for 28BYJ-48 or A4988/DRV8825 for NEMA)
 * - 12V power supply for motor
 * - USB cable for Arduino communication
 * 
 * Pin Connections:
 * - Motor driver IN1 → Arduino pin 8
 * - Motor driver IN2 → Arduino pin 9
 * - Motor driver IN3 → Arduino pin 10
 * - Motor driver IN4 → Arduino pin 11
 * - Motor driver VCC → 12V supply
 * - Motor driver GND → Arduino GND + Supply GND
 * 
 * Serial Protocol:
 * - Baud Rate: 9600
 * - Commands: Text-based, newline terminated
 * 
 * Author: GROCHENN Team
 * Version: 1.0
 */

#include <Stepper.h>

// ========================
// Configuration
// ========================

// Stepper motor steps per revolution
// 28BYJ-48: 2048 steps (with 64:1 gear ratio)
// NEMA 17: 200 steps (1.8° per step)
const int STEPS_PER_REV = 2048;  // Change to 200 for NEMA 17

// Pin configuration
const int MOTOR_PIN_1 = 8;
const int MOTOR_PIN_2 = 9;
const int MOTOR_PIN_3 = 10;
const int MOTOR_PIN_4 = 11;

// Serial communication
const long BAUD_RATE = 9600;
const int SERIAL_TIMEOUT = 100;  // milliseconds

// Motor speed (RPM)
int currentSpeed = 50;  // Default speed percentage (0-100)
int motorRPM = 10;      // Actual RPM sent to stepper (5-15 for 28BYJ-48)

// State tracking
float currentAngle = 0.0;
bool isHome = false;
bool isRotating = false;

// ========================
// Stepper Motor Object
// ========================
Stepper stepper(STEPS_PER_REV, MOTOR_PIN_1, MOTOR_PIN_3, MOTOR_PIN_2, MOTOR_PIN_4);

// ========================
// Setup Function
// ========================
void setup() {
  // Initialize serial communication
  Serial.begin(BAUD_RATE);
  Serial.setTimeout(SERIAL_TIMEOUT);
  
  // Set initial motor speed
  updateMotorSpeed(currentSpeed);
  
  // Startup delay
  delay(1000);
  
  // Send ready signal
  Serial.println("READY");
  Serial.flush();
}

// ========================
// Main Loop
// ========================
void loop() {
  // Check for incoming serial commands
  if (Serial.available() > 0) {
    String command = Serial.readStringUntil('\n');
    command.trim();  // Remove whitespace
    
    if (command.length() > 0) {
      processCommand(command);
    }
  }
  
  // Small delay to prevent serial buffer overflow
  delay(10);
}

// ========================
// Command Processing
// ========================
void processCommand(String cmd) {
  // PING - Connection test
  if (cmd == "PING") {
    Serial.println("OK");
  }
  
  // HOME - Set current position as home (0 degrees)
  else if (cmd == "HOME") {
    currentAngle = 0.0;
    isHome = true;
    Serial.println("OK:HOME_SET");
  }
  
  // GOTO:0 - Return to home position
  else if (cmd == "GOTO:0") {
    if (isHome) {
      float angle = -currentAngle;  // Calculate return angle
      rotateByAngle(angle);
      currentAngle = 0.0;
      Serial.println("OK:HOME");
    } else {
      Serial.println("ERROR:HOME_NOT_SET");
    }
  }
  
  // ROT:angle:speed:direction - Rotate by angle at speed
  // Example: ROT:45.0:75:CW
  else if (cmd.startsWith("ROT:")) {
    int idx1 = cmd.indexOf(':', 4);
    int idx2 = cmd.indexOf(':', idx1 + 1);
    
    if (idx1 > 0 && idx2 > 0) {
      float angle = cmd.substring(4, idx1).toFloat();
      int speed = cmd.substring(idx1 + 1, idx2).toInt();
      String direction = cmd.substring(idx2 + 1);
      
      // Update speed
      updateMotorSpeed(speed);
      
      // Adjust angle for direction
      if (direction == "CCW") {
        angle = -angle;
      }
      
      // Rotate
      rotateByAngle(angle);
      
      Serial.println("OK:ROTATED");
    } else {
      Serial.println("ERROR:INVALID_ROT_FORMAT");
    }
  }
  
  // SPEED:percentage - Set rotation speed (0-100)
  else if (cmd.startsWith("SPEED:")) {
    int speed = cmd.substring(6).toInt();
    updateMotorSpeed(speed);
    Serial.println("OK:SPEED_SET");
  }
  
  // STOP - Emergency stop (future: implement interruption)
  else if (cmd == "STOP") {
    isRotating = false;
    Serial.println("OK:STOPPED");
  }
  
  // STATUS - Get current status
  else if (cmd == "STATUS") {
    Serial.print("ANGLE:");
    Serial.print(currentAngle);
    Serial.print(",HOME:");
    Serial.print(isHome ? "YES" : "NO");
    Serial.print(",SPEED:");
    Serial.println(currentSpeed);
  }
  
  // Unknown command
  else {
    Serial.print("ERROR:UNKNOWN_CMD:");
    Serial.println(cmd);
  }
}

// ========================
// Rotation Function
// ========================
void rotateByAngle(float angle) {
  isRotating = true;
  
  // Calculate steps needed
  // 360 degrees = STEPS_PER_REV steps
  int steps = (int)((angle / 360.0) * STEPS_PER_REV);
  
  // Perform rotation
  stepper.step(steps);
  
  // Update current angle
  currentAngle += angle;
  
  // Normalize angle to 0-360 range
  while (currentAngle >= 360.0) {
    currentAngle -= 360.0;
  }
  while (currentAngle < 0.0) {
    currentAngle += 360.0;
  }
  
  // Wait for mechanical stabilization
  delay(500);
  
  // Send stable signal
  Serial.println("STABLE");
  
  isRotating = false;
}

// ========================
// Speed Update Function
// ========================
void updateMotorSpeed(int speedPercent) {
  // Constrain to 0-100 range
  speedPercent = constrain(speedPercent, 0, 100);
  currentSpeed = speedPercent;
  
  // Map to motor RPM
  // 28BYJ-48: 5-15 RPM safe range
  // NEMA 17: Can go higher (50-200 RPM)
  motorRPM = map(speedPercent, 0, 100, 5, 15);  // For 28BYJ-48
  
  // Update stepper speed
  stepper.setSpeed(motorRPM);
}

// ========================
// Utility Functions
// ========================

// Test sequence (optional - for manual testing)
void runTestSequence() {
  Serial.println("TEST:START");
  
  // Test 90-degree rotation
  rotateByAngle(90);
  delay(1000);
  
  rotateByAngle(90);
  delay(1000);
  
  rotateByAngle(90);
  delay(1000);
  
  rotateByAngle(90);
  delay(1000);
  
  Serial.println("TEST:COMPLETE");
}
