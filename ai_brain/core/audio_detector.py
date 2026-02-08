# core/audio_detector.py
"""
Audio Detection System
Voice recognition for product ordering
Supports Hindi/Hinglish commands like "10 packet Maggie", "do kilo chawal"
"""

import re
from typing import Dict, Optional, Tuple
import threading
import queue


class AudioDetector:
    """Audio-based product detection using speech recognition"""
    
    def __init__(self):
        """Initialize audio detector"""
        self.is_listening = False
        self.recognizer = None
        self.microphone = None
        self.audio_queue = queue.Queue()
        
        # Number words mapping (Hindi + English + Hinglish variations)
        self.number_words = {
            # Hindi numbers (multiple spellings)
            'ek': 1, 'एक': 1, 'aik': 1,
            'do': 2, 'दो': 2, 'doh': 2,
            'teen': 3, 'तीन': 3, 'tin': 3,
            'char': 4, 'चार': 4, 'chaar': 4,
            'paanch': 5, 'पांच': 5, 'panch': 5, 'paach': 5,
            'chhe': 6, 'छह': 6, 'chhah': 6, 'chha': 6, 'che': 6,
            'saat': 7, 'सात': 7, 'sat': 7,
            'aath': 8, 'आठ': 8, 'ath': 8, 'aath': 8,
            'nau': 9, 'नौ': 9, 'no': 9,
            'das': 10, 'दस': 10, 'dus': 10, 'duss': 10,
            'gyarah': 11, 'ग्यारह': 11, 'gyara': 11,
            'barah': 12, 'बारह': 12, 'bara': 12,
            'terah': 13, 'तेरह': 13, 'tera': 13,
            'chaudah': 14, 'चौदह': 14, 'chauda': 14,
            'pandrah': 15, 'पंद्रह': 15, 'pandra': 15,
            'solah': 16, 'सोलह': 16, 'sola': 16,
            'satrah': 17, 'सत्रह': 17, 'satra': 17,
            'atharah': 18, 'अठारह': 18, 'athara': 18,
            'unnis': 19, 'उन्नीस': 19, 'unees': 19,
            'bees': 20, 'बीस': 20, 'bis': 20, 'beess': 20,
            # English numbers
            'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
            'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
            'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15,
            'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20,
            # Common fractions (Hindi + English)
            'half': 0.5, 'adha': 0.5, 'आधा': 0.5, 'aadha': 0.5,
            'quarter': 0.25, 'paav': 0.25, 'पाव': 0.25, 'pav': 0.25,
            'dedh': 1.5, 'डेढ़': 1.5, 'dhai': 2.5, 'ढाई': 2.5,
            'sava': 1.25, 'सवा': 1.25,
        }
        
        # Unit words (Hindi + English + Hinglish)
        self.unit_words = {
            # Weight
            'kilo': 'kg', 'किलो': 'kg', 'kg': 'kg', 'kilo': 'kg', 'kilos': 'kg',
            'gram': 'g', 'ग्राम': 'g', 'g': 'g', 'gm': 'g', 'grams': 'g',
            # Count
            'packet': 'packet', 'पैकेट': 'packet', 'pack': 'packet', 'packets': 'packet',
            'piece': 'piece', 'टुकड़ा': 'piece', 'pcs': 'piece', 'pieces': 'piece',
            'bottle': 'bottle', 'बोतल': 'bottle', 'bottles': 'bottle', 'botal': 'bottle',
            'box': 'box', 'डिब्बा': 'box', 'boxes': 'box', 'dabba': 'box', 'डब्बा': 'box',
            'litre': 'L', 'लीटर': 'L', 'liter': 'L', 'L': 'L', 'litres': 'L', 'liters': 'L',
            'dozen': 'dozen', 'दर्जन': 'dozen', 'darjan': 'dozen',
        }
        
        # Action words (to detect intent - should be removed from product name)
        self.action_words = [
            'chahiye', 'चाहिए', 'want', 'need',
            'dedo', 'दे दो', 'give', 'de do', 'dena', 'देना',
            'lana', 'लाना', 'bring', 'la', 'lao', 'लाओ',
            'dikhao', 'दिखाओ', 'show', 'dikha', 'दिखा',
            'please', 'पर्लीज़', 'plz',
        ]
    
    def initialize(self) -> bool:
        """
        Initialize speech recognition
        
        Returns:
            True if successful
        """
        try:
            import speech_recognition as sr
            
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            
            # Adjust for ambient noise
            print("[AUDIO] Calibrating microphone...")
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
            
            print("[AUDIO] ✓ Audio detector initialized")
            return True
            
        except ImportError:
            print("❌ speech_recognition not installed")
            print("   Install: pip install SpeechRecognition pyaudio")
            return False
        except Exception as e:
            print(f"❌ Audio initialization failed: {e}")
            return False
    
    def parse_command(self, text: str) -> Optional[Dict]:
        """
        Parse voice command to extract product and quantity
        
        Args:
            text: Recognized speech text
        
        Returns:
            Dictionary with product_name, quantity, unit or None
        """
        if not text:
            return None
        
        text = text.lower().strip()
        print(f"[AUDIO] Parsing: '{text}'")
        
        # Extract quantity
        quantity = None
        unit = None
        
        # Try to find number (digits)
        digit_match = re.search(r'\b(\d+(?:\.\d+)?)\b', text)
        if digit_match:
            try:
                quantity = float(digit_match.group(1))
            except:
                pass
        
        # Try to find number words
        if quantity is None:
            for word, num in self.number_words.items():
                if word in text:
                    quantity = num
                    break
        
        # Extract unit
        for word, unit_name in self.unit_words.items():
            if word in text:
                unit = unit_name
                break
        
        # Extract product name (everything except numbers, units, action words)
        product_text = text
        
        # Remove numbers (digits)
        product_text = re.sub(r'\b\d+(?:\.\d+)?\b', '', product_text)
        
        # Remove number words (case-insensitive)
        for word in self.number_words.keys():
            # Use word boundaries for better matching
            product_text = re.sub(r'\b' + re.escape(word) + r'\b', '', product_text, flags=re.IGNORECASE)
        
        # Remove unit words (case-insensitive)
        for word in self.unit_words.keys():
            product_text = re.sub(r'\b' + re.escape(word) + r'\b', '', product_text, flags=re.IGNORECASE)
        
        # Remove action words (case-insensitive)
        for word in self.action_words:
            product_text = re.sub(r'\b' + re.escape(word) + r'\b', '', product_text, flags=re.IGNORECASE)
        
        # Clean up multiple spaces and trim
        product_text = ' '.join(product_text.split()).strip()
        
        # If we have a product name
        if product_text and len(product_text) > 1:
            result = {
                'product_name': product_text,
                'quantity': quantity if quantity else 1,
                'unit': unit if unit else 'piece',
                'original_text': text
            }
            
            print(f"[AUDIO] ✓ Parsed: {result['quantity']} {result['unit']} {result['product_name']}")
            return result
        
        print(f"[AUDIO] ⚠️ Could not parse product name")
        return None
    
    def listen_once(self, timeout: int = 5, phrase_time_limit: int = 5) -> Optional[str]:
        """
        Listen for a single command
        
        Args:
            timeout: Listening timeout in seconds
            phrase_time_limit: Maximum phrase duration
        
        Returns:
            Recognized text or None
        """
        if not self.recognizer or not self.microphone:
            print("❌ Audio not initialized")
            return None
        
        try:
            import speech_recognition as sr
            
            print("[AUDIO] 🎤 Listening...")
            
            with self.microphone as source:
                # Listen for audio
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )
            
            print("[AUDIO] 🔄 Recognizing...")
            
            # Recognize speech using Google Speech Recognition
            # Try multiple approaches for Hinglish support
            recognized_texts = []
            
            # Approach 1: Try Hinglish (mixed Hindi-English)
            try:
                text = self.recognizer.recognize_google(audio, language='hi-IN')
                recognized_texts.append(('Hindi', text))
                print(f"[AUDIO] ✓ Recognized (Hindi): {text}")
            except:
                pass
            
            # Approach 2: Try English-India
            try:
                text = self.recognizer.recognize_google(audio, language='en-IN')
                recognized_texts.append(('English', text))
                print(f"[AUDIO] ✓ Recognized (English): {text}")
            except:
                pass
            
            # Return the best result (prefer longer/more detailed)
            if recognized_texts:
                # Sort by length (longer is usually better)
                recognized_texts.sort(key=lambda x: len(x[1]), reverse=True)
                best_lang, best_text = recognized_texts[0]
                print(f"[AUDIO] Using {best_lang} recognition: {best_text}")
                return best_text
            
            print("[AUDIO] ⚠️ Could not recognize speech")
            return None
            
        except sr.WaitTimeoutError:
            print("[AUDIO] ⏱️ Listening timeout")
            return None
        except Exception as e:
            print(f"[AUDIO] ❌ Error: {e}")
            return None
    
    def listen_continuous(self, callback):
        """
        Continuous listening in background
        
        Args:
            callback: Function to call with recognized commands
        """
        if not self.recognizer or not self.microphone:
            print("❌ Audio not initialized")
            return
        
        def background_listen():
            import speech_recognition as sr
            
            with self.microphone as source:
                while self.is_listening:
                    try:
                        print("[AUDIO] 🎤 Listening...")
                        audio = self.recognizer.listen(source, timeout=2, phrase_time_limit=5)
                        
                        # Try to recognize (Hinglish support)
                        text = None
                        recognized_texts = []
                        
                        # Try Hindi
                        try:
                            hindi_text = self.recognizer.recognize_google(audio, language='hi-IN')
                            recognized_texts.append(hindi_text)
                        except:
                            pass
                        
                        # Try English
                        try:
                            english_text = self.recognizer.recognize_google(audio, language='en-IN')
                            recognized_texts.append(english_text)
                        except:
                            pass
                        
                        # Pick best result (longer is better)
                        if recognized_texts:
                            text = max(recognized_texts, key=len)
                        else:
                            continue
                        
                        if text:
                            print(f"[AUDIO] ✓ Recognized: {text}")
                            parsed = self.parse_command(text)
                            if parsed:
                                # Call callback safely
                                try:
                                    callback(parsed)
                                except Exception as cb_error:
                                    print(f"[AUDIO] Callback error: {cb_error}")
                    
                    except sr.WaitTimeoutError:
                        continue
                    except KeyboardInterrupt:
                        break
                    except Exception as e:
                        if self.is_listening:  # Only print if still listening
                            print(f"[AUDIO] Error: {e}")
                        continue  # Continue listening instead of breaking
        
        self.is_listening = True
        thread = threading.Thread(target=background_listen, daemon=True)
        thread.start()
    
    def stop_listening(self):
        """Stop continuous listening"""
        self.is_listening = False
        print("[AUDIO] Stopped listening")


# Global instance
_audio_detector = None


def get_audio_detector() -> AudioDetector:
    """Get global audio detector instance (singleton)"""
    global _audio_detector
    if _audio_detector is None:
        _audio_detector = AudioDetector()
    return _audio_detector

