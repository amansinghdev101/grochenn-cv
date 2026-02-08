# 🎤 Hinglish Voice Commands - Examples

## ✨ Hinglish Support

Ab tum **Hindi + English mix** kar ke bol sakte ho! System dono languages samajhta hai!

---

## 📝 Example Commands

### Pure Hindi:
```
🗣️ "दो किलो चावल"        → 2 kg chawal
🗣️ "पांच पैकेट बिस्कुट"   → 5 packet biscuit
🗣️ "तीन बोतल कोक"        → 3 bottle Coke
🗣️ "एक किलो आटा"         → 1 kg atta
```

### Pure English:
```
🗣️ "10 packet Maggie"    → 10 packet Maggie
🗣️ "5 bottle water"      → 5 bottle water
🗣️ "2 kg sugar"          → 2 kg sugar
🗣️ "3 piece bread"       → 3 piece bread
```

### Hinglish (Mixed):
```
🗣️ "do packet Maggie"     → 2 packet Maggie
🗣️ "5 kilo rice"          → 5 kg rice
🗣️ "teen bottle Coke"     → 3 bottle Coke
🗣️ "paanch packet chips"  → 5 packet chips
🗣️ "das gram masala"      → 10 g masala
🗣️ "ek litre milk"        → 1 L milk
```

### Common Hinglish Patterns:
```
🗣️ "do kilo chawal"       → 2 kg chawal
🗣️ "teen packet biscuit"  → 3 packet biscuit
🗣️ "char bottle Pepsi"    → 4 bottle Pepsi
🗣️ "paanch kilo atta"     → 5 kg atta
🗣️ "das packet Parle-G"   → 10 packet Parle-G
```

---

## 🔢 Number Variations

### Hindi Numbers (Multiple Spellings):
```
1  → ek, aik, एक
2  → do, doh, दो
3  → teen, tin, तीन
4  → char, chaar, चार
5  → paanch, panch, paach, पांच
6  → chhe, chhah, che, छह
7  → saat, sat, सात
8  → aath, ath, आठ
9  → nau, no, नौ
10 → das, dus, दस
```

### Fractions:
```
0.5  → half, adha, aadha, आधा
0.25 → quarter, paav, pav, पाव
1.25 → sava, सवा
1.5  → dedh, डेढ़
2.5  → dhai, ढाई
```

---

## 📦 Unit Variations

### Weight:
```
kg → kilo, kilos, kg, किलो
g  → gram, grams, gm, ग्राम
```

### Count:
```
packet → packet, packets, pack, पैकेट
piece  → piece, pieces, pcs, टुकड़ा
bottle → bottle, bottles, botal, बोतल
box    → box, boxes, dabba, डिब्बा, डब्बा
dozen  → dozen, darjan, दर्जन
```

### Volume:
```
L → litre, litres, liter, liters, लीटर
```

---

## 💡 Tips for Best Recognition

### ✅ DO:
- Speak clearly and naturally
- Use common Hinglish words
- Mix Hindi numbers + English products
- Use simple sentence structure
- Pause between words

### ❌ DON'T:
- Don't speak too fast
- Don't use complex sentences
- Don't mix too many languages
- Don't add extra words

---

## 🎯 Real-World Examples

### Grocery Store:
```
Customer: "do kilo chawal de do"
System: ✅ 2 kg chawal

Customer: "paanch packet Maggie chahiye"
System: ✅ 5 packet Maggie

Customer: "ek kilo atta aur teen packet biscuit"
System: ✅ 1 kg atta (first product)
        ⚠️ Multiple products not yet supported
```

### Retail Shop:
```
Customer: "10 packet Parle-G"
System: ✅ 10 packet Parle-G

Customer: "5 bottle Coke"
System: ✅ 5 bottle Coke

Customer: "teen packet chips"
System: ✅ 3 packet chips
```

---

## 🔄 How Hinglish Recognition Works

### Step 1: Dual Recognition
```
Audio Input: "do packet Maggie"
    ↓
Try Hindi API: "दो पैकेट मैगी"
Try English API: "do packet Maggie"
    ↓
Pick best result (longer/more detailed)
```

### Step 2: Smart Parsing
```
Text: "do packet Maggie"
    ↓
Number: "do" → 2 (Hindi word)
Unit: "packet" → packet (English word)
Product: "Maggie" → Maggie (English word)
    ↓
Result: 2 packet Maggie ✅
```

---

## 📊 Supported Combinations

| Hindi Number | English Unit | English Product | Works? |
|--------------|--------------|-----------------|--------|
| do | packet | Maggie | ✅ Yes |
| paanch | kilo | rice | ✅ Yes |
| teen | bottle | Coke | ✅ Yes |
| das | gram | masala | ✅ Yes |

| English Number | Hindi Unit | English Product | Works? |
|----------------|------------|-----------------|--------|
| 5 | kilo | rice | ✅ Yes |
| 10 | packet | Maggie | ✅ Yes |
| 3 | bottle | Coke | ✅ Yes |

| Hindi Number | Hindi Unit | Hindi Product | Works? |
|--------------|------------|---------------|--------|
| do | kilo | chawal | ✅ Yes |
| paanch | packet | biscuit | ✅ Yes |
| teen | bottle | paani | ✅ Yes |

---

## 🎤 Testing Hinglish

### Quick Test:
```bash
python test_audio.py
```

**Try these:**
1. "do packet Maggie"
2. "5 kilo rice"
3. "teen bottle Coke"
4. "paanch packet chips"

### Expected Output:
```
✓ Recognized: 'do packet Maggie'

✅ PARSED SUCCESSFULLY!
Product Name: maggie
Quantity: 2
Unit: packet
```

---

## 🚀 Pro Tips

### For Best Results:
1. **Use common Hinglish patterns:**
   - Hindi number + English product
   - "do packet Maggie" ✅
   - "paanch kilo rice" ✅

2. **Keep it simple:**
   - "[number] [unit] [product]"
   - Avoid extra words

3. **Speak naturally:**
   - Don't over-pronounce
   - Natural Hinglish accent works best

4. **Test your products:**
   - Train products with simple names
   - Avoid complex spellings

---

## 📱 Mobile-Friendly Commands

### Short & Sweet:
```
"do Maggie"        → 2 packet Maggie (default: packet)
"paanch Coke"      → 5 bottle Coke (default: bottle)
"ek kilo chawal"   → 1 kg chawal
```

---

## 🎉 Summary

✅ **Hindi numbers** work  
✅ **English numbers** work  
✅ **Hindi units** work  
✅ **English units** work  
✅ **Hindi products** work  
✅ **English products** work  
✅ **Mixed Hinglish** works!  

**Ab kisi bhi tarah se bolo - system samajh jayega! 🚀**

---

**Test karo aur enjoy karo! 🎤😊**


