import cv2
import pytesseract
from tkinter import Tk
from tkinter.filedialog import askopenfilename
import numpy as np
import re
import json

# Configure the Tesseract executable path
pytesseract.pytesseract.tesseract_cmd = r"C:\\Program Files\\Tesseract-OCR\\tesseract.exe"

class OCRBase:
    def preprocess_image(self, image_path):
        print(f"Preprocessing image: {image_path}")
        image = cv2.imread(image_path)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        bilateral_filtered = cv2.bilateralFilter(gray, 11, 17, 17)
        binary = cv2.adaptiveThreshold(bilateral_filtered, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2)
        kernel = np.ones((2, 2), np.uint8)
        cleaned = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
        return cleaned

    def extract_text(self, image_path):
        print(f"Extracting text from image: {image_path}")
        cleaned_image = self.preprocess_image(image_path)
        text = pytesseract.image_to_string(cleaned_image)
        return text

class AadharCardOCR(OCRBase):
    def extract_details(self, text):
        details = {}

        # Use regex to find the date of birth (in the format DD/MM/YYYY or similar)
        dob = re.search(r'\b\d{2}/\d{2}/\d{4}\b', text)
        if dob:
            details['Date of Birth'] = dob.group()

        # Use regex to find the Aadhaar card number (a 12-digit number)
        aadhaar_number = re.search(r'\b\d{4}\s\d{4}\s\d{4}\b', text)
        if aadhaar_number:
            details['Aadhaar Number'] = aadhaar_number.group()

        # Heuristic to find the name based on context
        name_match = re.search(r'(?i)name\s*[:\-\s]+(.+)', text)
        if name_match:
            details['Name'] = name_match.group(1).strip()
        return details

class PANCardOCR(OCRBase):
    def extract_details(self, text):
        details = {}
        # Use regex to find the PAN number (a typical format of 5 letters, 4 digits, and a letter)
        pan_number = re.search(r'\b[A-Z]{5}\d{4}[A-Z]\b', text)
        if pan_number:
            details['PAN Number'] = pan_number.group()

        # Use regex to find the date of birth (in the format DD/MM/YYYY or similar)
        dob = re.search(r'\b\d{2}/\d{2}/\d{4}\b', text)
        if dob:
            details['Date of Birth'] = dob.group()

        # Heuristic to find the name (look for "Name" label followed by text)
        name_match = re.search(r'Name\s*[:\-\s]*(.*)', text)
        if name_match:
            details['Name'] = name_match.group(1).strip()

        return details

def main():
    root = Tk()
    root.withdraw()  # Hide the root window

    # Ask user to upload Aadhaar image
    print("Please select the Aadhaar card image.")
    aadhaar_image_path = askopenfilename(title="Select Aadhaar Card Image", filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.bmp;*.tiff")])
    if not aadhaar_image_path:
        print("No Aadhaar image selected")
        return
    print(f"Aadhaar image selected: {aadhaar_image_path}")

    # Process Aadhaar image
    aadhaar_ocr = AadharCardOCR()
    aadhaar_text = aadhaar_ocr.extract_text(aadhaar_image_path)
    aadhaar_details = aadhaar_ocr.extract_details(aadhaar_text)
    print("Aadhaar Card Details:")
    for key, value in aadhaar_details.items():
        print(f"{key}: {value}")

    # Save Aadhaar details to a JSON file
    with open("aadhaar_details.json", "w") as json_file:
        json.dump(aadhaar_details, json_file, indent=4)
    print("Aadhaar details saved to aadhaar_details.json")

    # Ask user to upload PAN image
    print("Please select the PAN card image.")
    pan_image_path = askopenfilename(title="Select PAN Card Image", filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.bmp;*.tiff")])
    if not pan_image_path:
        print("No PAN image selected")
        return
    print(f"PAN image selected: {pan_image_path}")

    # Process PAN image
    pan_ocr = PANCardOCR()
    pan_text = pan_ocr.extract_text(pan_image_path)
    pan_details = pan_ocr.extract_details(pan_text)
    print("PAN Card Details:")
    for key, value in pan_details.items():
        print(f"{key}: {value}")

    # Save PAN details to a JSON file
    with open("pan_details.json", "w") as json_file:
        json.dump(pan_details, json_file, indent=4)
    print("PAN details saved to pan_details.json")

if __name__ == "__main__":
    main()
