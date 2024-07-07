from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static
urlpatterns = [
    path('', views.home, name='home'),
    path('upload-pan-card/', views.upload_pan_card, name='upload_pan_card'),
    path('download-pass/<str:visitor_pass_id>/', views.download_pass, name='download_pass'),
    # Other paths if any
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
