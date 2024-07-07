import cv2
import pytesseract
import numpy as np
import re
import json
from django.conf import settings
import os
import qrcode
from django.utils import timezone
from datetime import datetime, timedelta
from PIL import Image
from pyzbar.pyzbar import decode
from myapp.models import Extractedtext
# Set up Tesseract executable path (adjust as per your installation)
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
def generate_qr_code(data):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=3,
        border=1,
    )
    qr.add_data(data)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white")
    qr_code_filename = 'visitor_qr_code.png'
    # Ensure the path is correctly set relative to MEDIA_ROOT
    qr_code_filepath = os.path.join(settings.MEDIA_ROOT, qr_code_filename)
    qr_img.save(qr_code_filepath)
    return qr_code_filepath
def decode_qr_code(filepath):
    img = Image.open(filepath)
    decoded_objects = decode(img)
    if decoded_objects:
        return decoded_objects[0].data.decode("utf-8")
    return "No QR code data found"
def save_pan_details(pan_details, visit_datetime, email, age, phone_number, visit_duration):
    # Convert visit_datetime to an aware datetime if it's not already
    if timezone.is_naive(visit_datetime):
        visit_datetime = timezone.make_aware(visit_datetime)
    # Extract date of birth from PAN details
    if 'Date of Birth' in pan_details:
        dob_str = pan_details['Date of Birth']
        date_of_birth = datetime.strptime(dob_str, '%d/%m/%Y').date()
    else:
        date_of_birth = None
    # Extract name from PAN details
    name = pan_details.get('Name', '')
    # Calculate expiration time based on visit duration
    expiration_time = visit_datetime + timedelta(hours=visit_duration)
    # Create visitor object
    visitor = Extractedtext.objects.create(
        name=name,
        date_of_birth=date_of_birth,
        visit_datetime=visit_datetime,
        expiration_time=expiration_time,
        qr_code_active=True,
        email=email,
        age=age,
        phone_number=phone_number,
        duration=visit_duration
    )
    return visitor, pan_details