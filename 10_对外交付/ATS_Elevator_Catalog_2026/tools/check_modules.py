import sys
import os

modules = ['winrt', 'windows', 'pytesseract', 'easyocr', 'cv2', 'PIL']
for m in modules:
    try:
        __import__(m)
        print(f"{m}: available")
    except ImportError:
        print(f"{m}: NOT available")
