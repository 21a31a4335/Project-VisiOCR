from django import forms

class PANCardImageUploadForm(forms.Form):
    pan_image = forms.ImageField(label='Upload PAN Card Image')

class PANCardDetailsForm(forms.Form):
    email = forms.EmailField(label='Email')
    age = forms.IntegerField(label='Age')
    phone_number = forms.CharField(label='Phone Number')
    visit_date = forms.DateField(label='Visit Date', widget=forms.DateInput(attrs={'type': 'date'}))
    visit_time = forms.TimeField(label='Visit Time', widget=forms.TimeInput(format='%H:%M'))
    visit_duration = forms.IntegerField(label='Visit Duration (hours)', min_value=1)