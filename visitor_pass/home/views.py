from django.shortcuts import render, redirect
from .forms import VisitorPassForm
from .models import VisitorPass
import pytesseract
from PIL import Image
import re
from datetime import datetime, timedelta

# Path to the Tesseract executable
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def extract_text(image):
    try:
        img = Image.open(image)
        extracted_text = pytesseract.image_to_string(img)
        return extracted_text
    except Exception as e:
        print(f"Error: {e}")
        return ""

def match_details(text):
    aadhaar_pattern = r"\b\d{4}\s\d{4}\s\d{4}\b"
    dob_pattern = r"\b(?:0[1-9]|[12][0-9]|3[01])/(?:0[1-9]|1[0-2])/(?:19|20)\d{2}\b"

    aadhaar_number = re.search(aadhaar_pattern, text).group() if re.search(aadhaar_pattern, text) else None
    dob = re.search(dob_pattern, text).group() if re.search(dob_pattern, text) else None

    return aadhaar_number, dob

def validate_visit_date(visit_date):
    current_date = datetime.now().date()
    return visit_date > current_date + timedelta(days=1)

def home(request):
    if request.method == 'POST':
        form = VisitorPassForm(request.POST, request.FILES)
        if form.is_valid():
            # Extract details from the form
            visitor_pass = form.save(commit=False)
            aadhaar_image = form.cleaned_data['aadhaar_image']

            # Extract Aadhaar details from the image
            extracted_text = extract_text(aadhaar_image)
            aadhaar_number, dob = match_details(extracted_text)

            # Validate visit date
            if not validate_visit_date(visitor_pass.date_of_visiting):
                form.add_error('date_of_visiting', 'Date of visiting must be at least 24 hours ahead of the current date.')
                return render(request, 'home/home.html', {'form': form})

            # Set additional fields
            visitor_pass.visitor_pass_id = datetime.now().strftime('%Y%m%d%H%M%S')
            visitor_pass.aadhaar_number = aadhaar_number
            if dob:
                visitor_pass.dob = datetime.strptime(dob, '%d/%m/%Y').date()  # Convert to date object
            else:
                form.add_error('aadhaar_image', 'Failed to extract date of birth from Aadhaar image.')
                return render(request, 'home/home.html', {'form': form})

            # Save to the database
            visitor_pass.save()

            return render(request, 'home/visitor_pass.html', {'visitor_pass': visitor_pass})

    else:
        form = VisitorPassForm()

    return render(request, 'home/home.html', {'form': form})
