import cv2
import pytesseract
from tkinter import Tk
from tkinter.filedialog import askopenfilename
import numpy as np
import re
import json
import os
from datetime import datetime, timedelta
# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mynewproject.settings')
import django
django.setup()
from myapp.models import Extractedtext
# Configure the Tesseract executable path
pytesseract.pytesseract.tesseract_cmd = r"C:\\Program Files\\Tesseract-OCR\\tesseract.exe"

# Configure the Tesseract executable path
pytesseract.pytesseract.tesseract_cmd = r"C:\\Program Files\\Tesseract-OCR\\tesseract.exe"

class OCRBase:
    def preprocess_image(self, image_path):
        # Preprocessing the image for better OCR results
        image = cv2.imread(image_path)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        bilateral_filtered = cv2.bilateralFilter(gray, 11, 17, 17)
        binary = cv2.adaptiveThreshold(bilateral_filtered, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2)
        kernel = np.ones((2, 2), np.uint8)
        cleaned = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
        return cleaned

    def extract_text(self, image_path):
        # Extracting text from the preprocessed image
        cleaned_image = self.preprocess_image(image_path)
        text = pytesseract.image_to_string(cleaned_image, lang='eng')
        return text

class PANCardOCR(OCRBase):
    def extract_details(self, text):
        details = {}
        # Use regex to find the PAN number (a typical format of 5 letters, 4 digits, and a letter)
        pan_number = re.search(r'\b[A-Z]{5}\d{4}[A-Z]\b', text)
        if pan_number:
            details['PAN Number'] = pan_number.group()
        else:
            details['PAN Number'] = "PAN number not found"

        # Use regex to find the date of birth (in the format DD/MM/YYYY or similar)
        dob = re.search(r'\b\d{2}/\d{2}/\d{4}\b', text)
        if dob:
            details['Date of Birth'] = dob.group()

        # Heuristic to find the name (look for "Name" label followed by text)
        name_match = re.search(r'Name\s*[:\-\s]*(.*)', text)
        if name_match:
            details['Name'] = name_match.group(1).strip()
        else:
            details['Name'] = "Name not found"

        return details

def main():
    root = Tk()
    root.withdraw()  # Hide the root window
    # Ask user to upload PAN image
    pan_image_path = askopenfilename(title="Select PAN Card Image", filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.bmp;*.tiff")])
    if not pan_image_path:
        print("No PAN image selected")
        return

    # Process PAN image
    pan_ocr = PANCardOCR()
    pan_text = pan_ocr.extract_text(pan_image_path)
    pan_details = pan_ocr.extract_details(pan_text)

    # Print PAN Card Details
    for key, value in pan_details.items():
        print(f"{key}: {value}")

    # Save PAN details to a JSON file
    with open("pan_details.json", "w") as json_file:
        json.dump(pan_details, json_file, indent=4)
     # Save PAN details to the database
    if 'Date of Birth' in pan_details:
        date_of_birth = pan_details['Date of Birth']
        # Convert date_of_birth to the format YYYY-MM-DD
        date_of_birth = f"{date_of_birth[6:10]}-{date_of_birth[3:5]}-{date_of_birth[0:2]}"
    else:
        date_of_birth = None

    Extractedtext.objects.create(
        name=pan_details.get('Name', ''),
        date_of_birth=date_of_birth
    )
    print("PAN details saved to the database")

if __name__ == "__main__":
    main()
