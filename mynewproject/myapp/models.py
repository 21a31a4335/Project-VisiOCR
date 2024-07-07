from django.db import models
import uuid
class Extractedtext(models.Model):
    name = models.CharField(max_length=255)
    date_of_birth = models.DateField()
    visit_datetime = models.DateTimeField()
    expiration_time = models.DateTimeField()
    qr_code_active = models.BooleanField(default=True)
    email = models.EmailField()
    age = models.IntegerField()
    phone_number = models.CharField(max_length=15)
    duration = models.IntegerField(default=1)  # Add this line to include the duration field
    visitor_pass_id = models.UUIDField(default=uuid.uuid4, null=True, unique=False)  # Temporary configuration
    qr_code_url = models.URLField(max_length=200, blank=True)  # Add this field

    def __str__(self):
        return self.name