import io, hashlib
from pathlib import Path
from django.conf import settings
import segno
from PIL import Image
import cv2
import numpy as np

MEDIA_QR_DIR = Path(settings.MEDIA_ROOT) / 'qr'
MEDIA_QR_DIR.mkdir(parents=True, exist_ok=True)

def _safe_filename(content: str, fmt: str) -> str:
    h = hashlib.sha1(content.encode('utf-8')).hexdigest()[:10]
    return f"qr_{h}.{fmt.lower()}"

def generate_qr_image(data: str, fg: str, bg: str, scale: int, border: int, ec: str, fmt: str, logo_file=None) -> Path:
    qr = segno.make(data, error=ec)
    fname = _safe_filename(data + fg + bg + str(scale) + str(border) + ec + (logo_file.name if logo_file else ''), fmt)
    out_path = MEDIA_QR_DIR / fname

    if fmt.upper() == 'SVG':
        qr.save(out_path, kind='svg', scale=scale, border=border, dark=fg, light=bg)
        return out_path

    buf = io.BytesIO()
    qr.save(buf, kind='png', scale=scale, border=border, dark=fg, light=bg)
    buf.seek(0)
    base_img = Image.open(buf).convert('RGBA')

    if logo_file:
        try:
            logo = Image.open(logo_file).convert('RGBA')
            max_logo_w = base_img.width // 5
            ratio = min(max_logo_w / logo.width, max_logo_w / logo.height)
            logo = logo.resize((int(logo.width*ratio), int(logo.height*ratio)), Image.LANCZOS)
            pos = ((base_img.width - logo.width)//2, (base_img.height - logo.height)//2)
            base_img.alpha_composite(logo, dest=pos)
        except Exception:
            pass

    base_img.save(out_path, format='PNG')
    return out_path

def scan_qr_image(file) -> list[str]:
    data = np.frombuffer(file.read(), np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if img is None:
        return []
    det = cv2.QRCodeDetector()
    try:
        vals, _, _ = det.detectAndDecodeMulti(img)
        if isinstance(vals, list) and any(vals):
            return [v for v in vals if v]
    except Exception:
        pass
    val, _, _ = det.detectAndDecode(img)
    return [val] if val else []
