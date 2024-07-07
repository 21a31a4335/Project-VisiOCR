from django.shortcuts import render,get_object_or_404
from django.conf import settings
from django.template.loader import render_to_string
from django.http import HttpResponse
from .forms import PANCardDetailsForm, PANCardImageUploadForm
from .models import Extractedtext
from visi import PANCardOCR, generate_qr_code, save_pan_details
from django.utils import timezone
from datetime import datetime, timedelta
from django.utils.timezone import make_aware
import json
import os
import uuid
from weasyprint import HTML
def home(request):                                 
    pan_form = PANCardDetailsForm()
    image_form = PANCardImageUploadForm()
    return render(request, 'myapp/home.html', {'pan_form': pan_form, 'image_form': image_form})

def upload_pan_card(request):
    if request.method == 'POST':
        image_form = PANCardImageUploadForm(request.POST, request.FILES)
        details_form = PANCardDetailsForm(request.POST)

        if image_form.is_valid() and details_form.is_valid():
            # Save uploaded image temporarily or process as needed
            pan_image = request.FILES['pan_image']
            with open('temp_pan_image.jpg', 'wb+') as destination:
                for chunk in pan_image.chunks():
                    destination.write(chunk)

            # Extract text from PAN card image
            pan_ocr = PANCardOCR()
            pan_text = pan_ocr.extract_text('temp_pan_image.jpg')
            pan_details = pan_ocr.extract_details(pan_text)

            # Extract additional details from form
            email = details_form.cleaned_data['email']
            age = details_form.cleaned_data['age']
            phone_number = details_form.cleaned_data['phone_number']
            visit_date = details_form.cleaned_data['visit_date']
            visit_time = details_form.cleaned_data['visit_time']
            visit_duration = details_form.cleaned_data['visit_duration']

            # Combine visit_date and visit_time to create a complete datetime object
            visit_datetime = datetime.combine(visit_date, visit_time)
            
            # Calculate expiration time based on visit duration
            expiration_time = visit_datetime + timedelta(hours=visit_duration)
            # Convert to aware datetime if naive
            if timezone.is_naive(visit_datetime):
                visit_datetime = make_aware(visit_datetime)
            if timezone.is_naive(expiration_time):
                expiration_time = make_aware(expiration_time)
            visitor_pass_id = uuid.uuid4()
            
            # Save PAN details and process as needed
            visitor, pan_details = save_pan_details(pan_details, visit_datetime, email, age, phone_number, visit_duration)
            # Determine the pass status
            if expiration_time > timezone.now():
                pass_status = "Visitor Pass Valid"
            else:
                pass_status = "Visitor Pass Expired"
            # Prepare details to be encoded in the QR code
            short_visitor_pass_id = str(visitor_pass_id)[:8] 
            # Prepare details to be encoded in the QR code
            qr_data = {
                'visitor_pass_id': short_visitor_pass_id,  # Add visitor pass ID
                'name': visitor.name,
                'date_of_birth': visitor.date_of_birth.isoformat(),  # Convert date to string
                'visit_datetime': visit_datetime.isoformat(),  # Convert datetime to string
                'expiration_time': expiration_time.isoformat(),  # Convert datetime to string
                'status': pass_status,  # Pass status as a string
                'email': email,
                'age': age,
                'phone_number': phone_number,
                'duration': visit_duration,
            }
            # Convert details to JSON string for encoding in QR code
            qr_data_json = json.dumps(qr_data)
            # Generate QR code
            qr_code_filepath = generate_qr_code(qr_data_json)
            qr_code_url = settings.MEDIA_URL + os.path.basename(qr_code_filepath)
            # Example: Save to database using Extractedtext model
            extracted_text = Extractedtext.objects.create(
                visitor_pass_id=str(visitor_pass_id),
                name=visitor.name,
                date_of_birth=visitor.date_of_birth,
                visit_datetime=visitor.visit_datetime,
                expiration_time=visitor.expiration_time,
                qr_code_active=True,
                email=email,
                age=age,
                phone_number=phone_number,
                duration=visit_duration,
                qr_code_url=qr_code_url
            )

            # Render success.html with extracted text details
            return render(request, 'myapp/success.html', {
                'extracted_text': extracted_text,
                'qr_code_url': qr_code_url,
                'short_visitor_pass_id': short_visitor_pass_id,
            })

    else:
        image_form = PANCardImageUploadForm()
        details_form = PANCardDetailsForm()

    return render(request, 'myapp/upload_pan_card.html', {'image_form': image_form, 'details_form': details_form})

def download_pass(request, visitor_pass_id):
    visitor = get_object_or_404(Extractedtext, visitor_pass_id=visitor_pass_id)
    
    # Ensure qr_code_url is fetched correctly and handle cases where it might be empty
    qr_code_url = visitor.qr_code_url if visitor.qr_code_url else ''

    context = {
        'extracted_text': visitor,
        'qr_code_url': qr_code_url,
        'short_visitor_pass_id': str(visitor_pass_id)[:8],  # Extract the first 8 characters for short ID
        # Add other context variables as needed
    }

    # Render visitor_pass_pdf.html with context
    html_string = render_to_string('myapp/visitor_pass_pdf.html', context)

    # Generate PDF
    html = HTML(string=html_string)
    pdf_file = html.write_pdf()

    # Prepare HTTP response with PDF content
    response = HttpResponse(pdf_file, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename=Visitor_Pass_{visitor_pass_id}.pdf'

    return response