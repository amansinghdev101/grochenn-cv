#!/usr/bin/env python3
"""
Test audio parsing improvements
Verify that action words are properly removed
"""

import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from ai_brain.core.audio_detector import get_audio_detector


def test_parsing():
    """Test various parsing scenarios"""
    audio = get_audio_detector()
    
    test_cases = [
        # (input text, expected product name)
        ("2 kilo chawal dena", "chawal"),
        ("10 packet Maggie chahiye", "Maggie"),
        ("do kilo atta lana", "atta"),
        ("5 bottle Coke de do", "Coke"),
        ("teen packet biscuit dikhao", "biscuit"),
        ("paanch kilo rice please", "rice"),
        ("ek litre milk", "milk"),
    ]
    
    print("="*60)
    print("🧪 TESTING AUDIO PARSING")
    print("="*60)
    print()
    
    passed = 0
    failed = 0
    
    for text, expected_product in test_cases:
        print(f"Input: '{text}'")
        
        result = audio.parse_command(text)
        
        if result:
            actual_product = result['product_name']
            quantity = result['quantity']
            unit = result['unit']
            
            # Check if product name matches
            if actual_product.lower() == expected_product.lower():
                print(f"✅ PASS: Product='{actual_product}', Quantity={quantity}, Unit={unit}")
                passed += 1
            else:
                print(f"❌ FAIL: Expected '{expected_product}', Got '{actual_product}'")
                print(f"   Quantity={quantity}, Unit={unit}")
                failed += 1
        else:
            print(f"❌ FAIL: Could not parse")
            failed += 1
        
        print()
    
    print("="*60)
    print(f"Results: {passed} passed, {failed} failed")
    print("="*60)
    
    return failed == 0


if __name__ == "__main__":
    success = test_parsing()
    sys.exit(0 if success else 1)


