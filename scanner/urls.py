from django.urls import path
from .views import generate_view, scan_view, history_view, download_media

urlpatterns = [
    path('generate/', generate_view, name='scanner-generate'),
    path('scan/', scan_view, name='scanner-scan'),
    path('history/', history_view, name='scanner-history'),
    path('media/<str:filename>/', download_media, name='scanner-file'),  # optional direct-download route
]
