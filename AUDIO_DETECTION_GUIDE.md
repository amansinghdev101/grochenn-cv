# 🎤 Audio/Voice Detection Guide

## Overview

GROCHENN ab **voice commands** support karta hai! Customers bol sakte hain aur system automatically product aur quantity detect kar lega.

## Features

✅ **Hindi + English** support  
✅ **Number recognition** (digits + words)  
✅ **Unit detection** (kg, packet, bottle, etc.)  
✅ **Real-time processing**  
✅ **Product matching** from registry  

---

## Installation

### Step 1: Install Dependencies

```bash
pip install SpeechRecognition pyaudio
```

### Windows Users:

Agar `pyaudio` install nahi ho raha:

```bash
pip install pipwin
pipwin install pyaudio
```

### Linux Users:

```bash
sudo apt-get install portaudio19-dev python3-pyaudio
pip install SpeechRecognition pyaudio
```

### Mac Users:

```bash
brew install portaudio
pip install SpeechRecognition pyaudio
```

---

## Testing

### Quick Test:

```bash
python test_audio.py
```

Yeh script:
1. Microphone calibrate karega
2. 5 seconds listening karega
3. Speech recognize karega
4. Product aur quantity parse karega

---

## Usage

### In Main Application:

1. **Start Application:**
   ```bash
   python main.py
   ```

2. **Go to Detection Tab**

3. **Enable Voice Detection:**
   - Check the box: **"🎤 Voice Detection (Speak orders)"**

4. **Speak Your Order:**
   - "10 packet Maggie"
   - "do kilo chawal"
   - "5 bottle Coke"
   - "teen packet biscuit"

5. **See Results:**
   - Parsed orders appear in "Voice Orders" section
   - Product matched from registry
   - Quantity and unit extracted

---

## Supported Commands

### Hindi Numbers:
```
ek (1), do (2), teen (3), char (4), paanch (5)
chhe (6), saat (7), aath (8), nau (9), das (10)
gyarah (11), barah (12), ... bees (20)
```

### English Numbers:
```
one, two, three, four, five, six, seven, eight, nine, ten
eleven, twelve, ... twenty
```

### Fractions:
```
half, adha (0.5)
quarter, paav (0.25)
```

### Units:
```
Weight: kilo, kg, gram, g
Count: packet, piece, bottle, box
Volume: litre, liter, L
```

### Example Commands:

| Command | Product | Quantity | Unit |
|---------|---------|----------|------|
| "10 packet Maggie" | Maggie | 10 | packet |
| "do kilo chawal" | chawal | 2 | kg |
| "5 bottle Coke" | Coke | 5 | bottle |
| "teen packet biscuit" | biscuit | 3 | packet |
| "half kilo sugar" | sugar | 0.5 | kg |
| "paanch litre milk" | milk | 5 | L |

---

## How It Works

### 1. Speech Recognition:
- Uses Google Speech Recognition API
- Tries Hindi first, fallback to English
- Works offline with local models (optional)

### 2. Command Parsing:
```python
"10 packet Maggie"
    ↓
{
  'product_name': 'maggie',
  'quantity': 10,
  'unit': 'packet'
}
```

### 3. Product Matching:
- Searches in product registry
- Case-insensitive matching
- Shows product SKU if found

### 4. Display:
- Real-time display in UI
- Shows matched product or "not found"
- Logs all voice orders

---

## Troubleshooting

### ❌ "Audio detection failed to initialize"

**Solution:**
```bash
pip install --upgrade SpeechRecognition pyaudio
```

### ❌ "No speech detected"

**Causes:**
1. Microphone not working
2. Microphone permissions not granted
3. Speaking too softly

**Solution:**
- Check microphone in system settings
- Speak clearly and loudly
- Reduce background noise

### ❌ "Could not parse command"

**Causes:**
1. Unclear speech
2. Complex sentence structure
3. Unsupported language

**Solution:**
- Speak simple commands: "[number] [unit] [product]"
- Use supported units (kg, packet, bottle)
- Avoid extra words

### ❌ "Product not found"

**Cause:** Product not trained/registered

**Solution:**
1. Go to Training tab
2. Train the product first
3. Try voice command again

---

## Advanced Configuration

### Change Language:

Edit `ai_brain/core/audio_detector.py`:

```python
# For English only:
text = self.recognizer.recognize_google(audio, language='en-US')

# For Hindi only:
text = self.recognizer.recognize_google(audio, language='hi-IN')

# For other languages:
# Marathi: 'mr-IN'
# Tamil: 'ta-IN'
# Bengali: 'bn-IN'
```

### Add Custom Units:

```python
self.unit_words = {
    'dozen': 'dozen',  # Add dozen
    'carton': 'carton',  # Add carton
    # ... add more
}
```

### Add Custom Number Words:

```python
self.number_words = {
    'sava': 1.25,  # सवा (1.25)
    'dedh': 1.5,   # डेढ़ (1.5)
    # ... add more
}
```

---

## API Reference

### AudioDetector Class:

```python
from ai_brain.core.audio_detector import get_audio_detector

audio = get_audio_detector()

# Initialize
audio.initialize()

# Listen once
text = audio.listen_once(timeout=5)

# Parse command
result = audio.parse_command(text)
# Returns: {'product_name': str, 'quantity': float, 'unit': str}

# Continuous listening
audio.listen_continuous(callback_function)

# Stop listening
audio.stop_listening()
```

---

## Performance Tips

1. **Quiet Environment:** Reduce background noise
2. **Clear Speech:** Speak clearly and at normal pace
3. **Simple Commands:** Use format: "number unit product"
4. **Microphone Quality:** Use good quality microphone
5. **Internet Connection:** Google API requires internet

---

## Future Enhancements

🔜 **Offline Mode:** Local speech recognition  
🔜 **More Languages:** Regional language support  
🔜 **Custom Wake Word:** "Hey GROCHENN"  
🔜 **Order Confirmation:** Voice feedback  
🔜 **Multi-product Orders:** "2 Maggie and 3 Coke"  

---

## Support

Issues? Questions?
- Check microphone permissions
- Test with `test_audio.py`
- Verify dependencies installed
- Check internet connection

---

**Happy Voice Ordering! 🎤🛒**


