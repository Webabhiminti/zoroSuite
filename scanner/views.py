import time
from pathlib import Path
from django.http import FileResponse, Http404
from django.shortcuts import render, redirect
from django.urls import reverse
from django.conf import settings
from .forms import GenerateForm, ScanForm
from .services import generate_qr_image, scan_qr_image
from .models import QREvent

def _ip(request):
    return (request.META.get('HTTP_X_FORWARDED_FOR','').split(',')[0] or request.META.get('REMOTE_ADDR'))

def generate_view(request):
    if request.method == 'POST':
        form = GenerateForm(request.POST, request.FILES)
        if form.is_valid():
            t0 = time.perf_counter()
            path = generate_qr_image(
                data=form.cleaned_data['qrdata'],
                fg=form.cleaned_data['fg_color'],
                bg=form.cleaned_data['bg_color'],
                scale=form.cleaned_data['scale'],
                border=form.cleaned_data['border'],
                ec=form.cleaned_data['ec_level'],
                fmt=form.cleaned_data['fmt'],
                logo_file=form.cleaned_data['logo_file'] if form.cleaned_data.get('logo') else None,
            )
            dt = int((time.perf_counter()-t0)*1000)
            QREvent.objects.create(
                kind='GENERATE', content=form.cleaned_data['qrdata'], image_path=str(path.relative_to(settings.MEDIA_ROOT)),
                image_format=form.cleaned_data['fmt'], fg_color=form.cleaned_data['fg_color'], bg_color=form.cleaned_data['bg_color'],
                scale=form.cleaned_data['scale'], border=form.cleaned_data['border'], ec_level=form.cleaned_data['ec_level'],
                logo=bool(form.cleaned_data.get('logo')), duration_ms=dt, source_ip=_ip(request), user_agent=request.META.get('HTTP_USER_AGENT','')
            )
            file_url = f"{settings.MEDIA_URL}qr/{path.name}"
            return redirect(reverse('scanner-generate') + f'?ok=1&file={file_url}')
    else:
        form = GenerateForm()
    file_url = request.GET.get('file')
    ok = request.GET.get('ok')
    return render(request, 'scanner/generate.html', {'form': form, 'file': file_url, 'ok': ok})

def scan_view(request):
    results = None
    if request.method == 'POST':
        form = ScanForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                t0 = time.perf_counter()
                results = scan_qr_image(form.cleaned_data['image'])
                dt = int((time.perf_counter()-t0)*1000)
                QREvent.objects.create(
                    kind='SCAN', content='\n'.join(results), success=bool(results), duration_ms=dt,
                    source_ip=_ip(request), user_agent=request.META.get('HTTP_USER_AGENT','')
                )
            except Exception as e:
                QREvent.objects.create(kind='SCAN', content='', success=False, error=str(e), source_ip=_ip(request))
                results = []
    else:
        form = ScanForm()
    return render(request, 'scanner/scan.html', {'form': form, 'results': results})

def history_view(request):
    qs = QREvent.objects.all()
    kind = request.GET.get('kind')
    if kind in ('GENERATE','SCAN'):
        qs = qs.filter(kind=kind)
    return render(request, 'scanner/history.html', {'events': qs[:200]})

def download_media(request, filename: str):
    path = Path(settings.MEDIA_ROOT) / 'qr' / filename
    if not path.exists():
        raise Http404
    return FileResponse(open(path, 'rb'), as_attachment=True, filename=filename)
