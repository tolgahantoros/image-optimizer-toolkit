from pathlib import Path
import re

def is_angle_folder(name):
    """Klasör isminin açı klasörü olup olmadığını kontrol eder"""
    name = name.lower()
    
    # Açı kelimeleri (tam kelime olarak)
    angle_words = ['on', 'arka', 'sag', 'sol']
    
    # Pattern 1: Başında rakam + ayırıcı + açı kelimesi
    for word in angle_words:
        if re.search(rf'^\d+[-_]+{word}', name):
            return True
        # Pattern 2: Açı kelimesi + ayırıcı
        if re.search(rf'^{word}[-_]', name):
            return True
        # Pattern 3: Ayırıcı + açı kelimesi + ayırıcı
        if re.search(rf'[-_]{word}[-_]', name):
            return True
    
    # Özel durum: capraz içeren klasörler
    if 'capraz' in name and re.search(r'\d.*capraz|capraz.*\d', name):
        return True
    
    # Özel durum: kapak klasörleri
    if re.search(r'^\d+[-_].*kapak', name):
        return True
    
    return False

# Test cases
test_names = [
    '3_kat_sifon_sufle',
    'baglamali_bone_likrali_penye',
    '1-_on',
    '01-on',
    'on_kemerli',
    '02-sol_capraz',
    '5-_kapak',
    'afgan_cilbabi'
]

print("Test Sonuçları:")
print("="*60)
for name in test_names:
    result = is_angle_folder(name)
    symbol = "✓" if result else "✗"
    print(f"{symbol} {name:40} → {result}")
