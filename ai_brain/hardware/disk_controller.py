# hardware/disk_controller.py
"""
Rotating Disk Controller
Arduino/Stepper motor se serial communication
360° rotation for multi-angle product capture
"""

import time
import serial
from typing import Optional, Callable
from enum import Enum
from ai_brain.utils.config import get_config


class RotationDirection(Enum):
    """Rotation direction enum"""
    CLOCKWISE = "CW"
    COUNTER_CLOCKWISE = "CCW"


class DiskController:
    """Rotating disk hardware controller"""
    
    def __init__(self, port: Optional[str] = None, baud_rate: Optional[int] = None):
        """
        Initialize disk controller
        
        Args:
            port: Serial port (e.g., 'COM3' on Windows, '/dev/ttyUSB0' on Linux)
            baud_rate: Serial baud rate (default: 9600)
        """
        self.config = get_config()
        
        # Serial configuration
        self.port = port or self.config.get('rotating_disk.port', 'COM3')
        self.baud_rate = baud_rate or self.config.get('rotating_disk.baud_rate', 9600)
        self.timeout = 2.0  # seconds
        
        # Rotation parameters
        self.rotation_steps = self.config.get('rotating_disk.rotation_steps', 36)
        self.rotation_speed = self.config.get('rotating_disk.rotation_speed', 50)
        self.capture_delay = self.config.get('rotating_disk.capture_delay', 1.0)
        self.enabled = self.config.get('rotating_disk.enabled', True)
        
        # Serial connection
        self.serial_conn: Optional[serial.Serial] = None
        self.is_connected = False
        
        # State tracking
        self.current_angle = 0.0
        self.is_rotating = False
        self.home_position_set = False
        
        # Initialize connection if enabled
        if self.enabled:
            self.connect()
    
    def connect(self) -> bool:
        """
        Connect to Arduino via serial port
        
        Returns:
            True if connected successfully
        """
        if self.is_connected:
            print("[DISK] Already connected")
            return True
        
        print(f"[DISK] Connecting to {self.port} @ {self.baud_rate} baud...")
        
        try:
            self.serial_conn = serial.Serial(
                port=self.port,
                baudrate=self.baud_rate,
                timeout=self.timeout,
                write_timeout=self.timeout
            )
            
            # Wait for Arduino to initialize
            time.sleep(2.0)
            
            # Flush buffers
            self.serial_conn.reset_input_buffer()
            self.serial_conn.reset_output_buffer()
            
            # Test connection
            if self._send_command("PING"):
                self.is_connected = True
                print(f"✓ Disk controller connected: {self.port}")
                return True
            else:
                print("❌ Failed to communicate with disk controller")
                self.serial_conn.close()
                return False
                
        except serial.SerialException as e:
            print(f"❌ Serial connection error: {e}")
            print(f"⚠️  Make sure:")
            print(f"   1. Arduino is connected to {self.port}")
            print(f"   2. No other program is using the port")
            print(f"   3. Arduino driver is installed")
            return False
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from serial port"""
        if self.serial_conn and self.is_connected:
            try:
                # Return to home position before disconnect
                if self.home_position_set:
                    self.go_to_home()
                
                self.serial_conn.close()
                self.is_connected = False
                print("✓ Disk controller disconnected")
            except Exception as e:
                print(f"⚠️  Error disconnecting: {e}")
    
    def _send_command(self, command: str, wait_response: bool = True) -> Optional[str]:
        """
        Send command to Arduino
        
        Args:
            command: Command string
            wait_response: Wait for response
        
        Returns:
            Response string or None
        """
        if not self.is_connected or not self.serial_conn:
            print("❌ Not connected to disk controller")
            return None
        
        try:
            # Send command (add newline)
            cmd_bytes = (command + '\n').encode('utf-8')
            self.serial_conn.write(cmd_bytes)
            
            if not wait_response:
                return "OK"
            
            # Read response
            response = self.serial_conn.readline().decode('utf-8').strip()
            
            return response
            
        except Exception as e:
            print(f"❌ Command error: {e}")
            return None
    
    def set_home_position(self) -> bool:
        """
        Set current position as home (0 degrees)
        
        Returns:
            True if successful
        """
        response = self._send_command("HOME")
        
        if response and "OK" in response:
            self.current_angle = 0.0
            self.home_position_set = True
            print("✓ Home position set")
            return True
        else:
            print("❌ Failed to set home position")
            return False
    
    def go_to_home(self) -> bool:
        """
        Rotate back to home position
        
        Returns:
            True if successful
        """
        if not self.home_position_set:
            print("⚠️  Home position not set")
            return False
        
        print("[DISK] Returning to home position...")
        response = self._send_command("GOTO:0")
        
        if response and "OK" in response:
            self.current_angle = 0.0
            print("✓ Returned to home")
            return True
        else:
            print("❌ Failed to return to home")
            return False
    
    def rotate(self, angle: float, speed: Optional[int] = None,
              direction: RotationDirection = RotationDirection.CLOCKWISE) -> bool:
        """
        Rotate disk by specified angle
        
        Args:
            angle: Rotation angle in degrees (0-360)
            speed: Rotation speed (0-100), uses config if None
            direction: Rotation direction
        
        Returns:
            True if successful
        """
        if not self.is_connected:
            print("❌ Not connected")
            return False
        
        if speed is None:
            speed = self.rotation_speed
        
        # Validate inputs
        angle = max(0, min(360, angle))
        speed = max(0, min(100, speed))
        
        # Build command: ROT:{angle}:{speed}:{direction}
        command = f"ROT:{angle:.2f}:{speed}:{direction.value}"
        
        print(f"[DISK] Rotating {angle}° {direction.value} @ {speed}% speed...")
        self.is_rotating = True
        
        response = self._send_command(command)
        
        if response and "OK" in response:
            # Update current angle
            if direction == RotationDirection.CLOCKWISE:
                self.current_angle = (self.current_angle + angle) % 360
            else:
                self.current_angle = (self.current_angle - angle) % 360
            
            # Wait for stabilization
            time.sleep(self.capture_delay)
            
            self.is_rotating = False
            print(f"✓ Rotation complete (current: {self.current_angle:.1f}°)")
            return True
        else:
            self.is_rotating = False
            print("❌ Rotation failed")
            return False
    
    def rotate_full_circle(self, callback: Optional[Callable] = None,
                          steps: Optional[int] = None) -> bool:
        """
        Perform full 360° rotation with stops for image capture
        
        Args:
            callback: Function to call at each step (e.g., capture image)
            steps: Number of steps (uses config if None)
        
        Returns:
            True if successful
        """
        if not self.is_connected:
            print("❌ Not connected")
            return False
        
        if steps is None:
            steps = self.rotation_steps
        
        angle_per_step = 360.0 / steps
        
        print(f"[DISK] Starting full rotation: {steps} steps ({angle_per_step:.1f}° each)")
        
        # Return to home first
        if self.home_position_set:
            self.go_to_home()
        else:
            self.set_home_position()
        
        success_count = 0
        
        for i in range(steps):
            print(f"  Step {i+1}/{steps} - Angle: {self.current_angle:.1f}°")
            
            # Execute callback (e.g., capture image)
            if callback:
                try:
                    callback(i, self.current_angle)
                except Exception as e:
                    print(f"⚠️  Callback error at step {i}: {e}")
            
            # Rotate to next position (except last step)
            if i < steps - 1:
                if not self.rotate(angle_per_step):
                    print(f"❌ Rotation failed at step {i+1}")
                    break
                success_count += 1
            else:
                success_count += 1
        
        # Return to home
        self.go_to_home()
        
        print(f"✓ Full rotation complete: {success_count}/{steps} steps successful")
        return success_count == steps
    
    def set_speed(self, speed: int) -> bool:
        """
        Set rotation speed
        
        Args:
            speed: Speed percentage (0-100)
        
        Returns:
            True if successful
        """
        speed = max(0, min(100, speed))
        self.rotation_speed = speed
        
        command = f"SPEED:{speed}"
        response = self._send_command(command)
        
        if response and "OK" in response:
            print(f"✓ Speed set to {speed}%")
            return True
        else:
            print("❌ Failed to set speed")
            return False
    
    def stop(self) -> bool:
        """
        Emergency stop - halt rotation immediately
        
        Returns:
            True if successful
        """
        response = self._send_command("STOP")
        
        if response and "OK" in response:
            self.is_rotating = False
            print("✓ Rotation stopped")
            return True
        else:
            print("❌ Stop command failed")
            return False
    
    def get_status(self) -> dict:
        """
        Get current disk controller status
        
        Returns:
            Status dictionary
        """
        return {
            "connected": self.is_connected,
            "port": self.port,
            "current_angle": self.current_angle,
            "is_rotating": self.is_rotating,
            "home_set": self.home_position_set,
            "rotation_speed": self.rotation_speed,
            "rotation_steps": self.rotation_steps
        }
    
    def calibrate(self) -> bool:
        """
        Perform calibration routine
        
        Returns:
            True if successful
        """
        print("[DISK] Starting calibration...")
        
        if not self.is_connected:
            if not self.connect():
                return False
        
        # Set home position
        if not self.set_home_position():
            return False
        
        # Test rotation
        print("[DISK] Testing rotation...")
        if not self.rotate(90):
            return False
        
        time.sleep(0.5)
        
        if not self.rotate(90):
            return False
        
        # Return to home
        if not self.go_to_home():
            return False
        
        print("✓ Calibration complete")
        return True
    
    def __enter__(self):
        """Context manager entry"""
        if not self.is_connected:
            self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()


# Global instance
_disk_controller = None


def get_disk_controller() -> DiskController:
    """Get global disk controller instance (singleton)"""
    global _disk_controller
    if _disk_controller is None:
        _disk_controller = DiskController()
    return _disk_controller


# Arduino sample code reference
ARDUINO_SAMPLE_CODE = """
/*
 * GROCHENN Rotating Disk Controller - Arduino Code
 * Stepper motor control for product capture
 * 
 * Hardware:
 * - Arduino Uno/Nano
 * - Stepper motor (28BYJ-48 or similar)
 * - Motor driver (ULN2003 or A4988)
 * - 12V power supply
 * 
 * Connections:
 * - Motor driver IN1-IN4 to Arduino pins 8-11
 * - Motor driver power to 12V supply
 * - Arduino GND to driver GND
 */

#include <Stepper.h>

// Motor configuration
const int STEPS_PER_REV = 2048;  // 28BYJ-48 steps per revolution
Stepper stepper(STEPS_PER_REV, 8, 10, 9, 11);

// State variables
float currentAngle = 0.0;
int currentSpeed = 50;  // RPM
bool isHome = false;

void setup() {
  Serial.begin(9600);
  stepper.setSpeed(currentSpeed);
  Serial.println("READY");
}

void loop() {
  if (Serial.available() > 0) {
    String command = Serial.readStringUntil('\\n');
    command.trim();
    
    processCommand(command);
  }
}

void processCommand(String cmd) {
  if (cmd == "PING") {
    Serial.println("OK");
  }
  else if (cmd == "HOME") {
    currentAngle = 0.0;
    isHome = true;
    Serial.println("OK:HOME_SET");
  }
  else if (cmd == "GOTO:0") {
    // Return to home
    if (isHome) {
      float angle = -currentAngle;
      rotateByAngle(angle);
      currentAngle = 0.0;
      Serial.println("OK:HOME");
    }
  }
  else if (cmd.startsWith("ROT:")) {
    // ROT:angle:speed:direction
    int idx1 = cmd.indexOf(':', 4);
    int idx2 = cmd.indexOf(':', idx1 + 1);
    
    float angle = cmd.substring(4, idx1).toFloat();
    int speed = cmd.substring(idx1 + 1, idx2).toInt();
    String dir = cmd.substring(idx2 + 1);
    
    setSpeed(speed);
    
    if (dir == "CCW") {
      angle = -angle;
    }
    
    rotateByAngle(angle);
    Serial.println("OK:ROTATED");
  }
  else if (cmd.startsWith("SPEED:")) {
    int speed = cmd.substring(6).toInt();
    setSpeed(speed);
    Serial.println("OK:SPEED_SET");
  }
  else if (cmd == "STOP") {
    // Emergency stop
    Serial.println("OK:STOPPED");
  }
  else {
    Serial.println("ERROR:UNKNOWN_CMD");
  }
}

void rotateByAngle(float angle) {
  int steps = (int)((angle / 360.0) * STEPS_PER_REV);
  stepper.step(steps);
  
  // Wait for stabilization
  delay(500);
  
  // Send stable signal
  Serial.println("STABLE");
}

void setSpeed(int speedPercent) {
  currentSpeed = map(speedPercent, 0, 100, 5, 15);  // 5-15 RPM
  stepper.setSpeed(currentSpeed);
}
"""
