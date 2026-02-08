#!/usr/bin/env python3
"""
Test Audio Detection
Quick test for voice recognition functionality
"""

import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from ai_brain.core.audio_detector import get_audio_detector


def main():
    """Test audio detection"""
    print("="*60)
    print("🎤 AUDIO DETECTION TEST")
    print("="*60)
    print()
    
    # Initialize audio detector
    print("Initializing audio detector...")
    audio = get_audio_detector()
    
    if not audio.initialize():
        print("\n❌ Failed to initialize audio")
        print("\nInstall dependencies:")
        print("  pip install SpeechRecognition pyaudio")
        print("\nNote: On Windows, you may need:")
        print("  pip install pipwin")
        print("  pipwin install pyaudio")
        return 1
    
    print("\n✓ Audio detector initialized!")
    print()
    print("="*60)
    print("VOICE COMMAND TEST")
    print("="*60)
    print()
    print("Examples to try:")
    print("  - '10 packet Maggie'")
    print("  - 'do kilo chawal'")
    print("  - '5 bottle Coke'")
    print("  - 'teen packet biscuit'")
    print()
    print("Speak now (you have 5 seconds)...")
    print()
    
    # Listen for command
    text = audio.listen_once(timeout=5, phrase_time_limit=5)
    
    if text:
        print(f"\n✓ Recognized: '{text}'")
        print()
        
        # Parse command
        parsed = audio.parse_command(text)
        
        if parsed:
            print("="*60)
            print("✅ PARSED SUCCESSFULLY!")
            print("="*60)
            print(f"Product Name: {parsed['product_name']}")
            print(f"Quantity: {parsed['quantity']}")
            print(f"Unit: {parsed['unit']}")
            print(f"Original Text: {parsed['original_text']}")
            print("="*60)
            return 0
        else:
            print("⚠️  Could not parse command")
            print("   Try speaking more clearly")
            return 1
    else:
        print("\n⚠️  No speech detected")
        print("   Make sure your microphone is working")
        return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user")
        sys.exit(0)


