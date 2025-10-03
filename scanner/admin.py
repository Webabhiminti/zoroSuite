from django.contrib import admin
from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from .models import QREvent
import csv

@admin.register(QREvent)
class QREventAdmin(admin.ModelAdmin):
    list_display = ("kind","success","created_at","short_content","image_format","scale","ec_level","duration_ms")
    list_filter = ("kind","success","ec_level","created_at")
    search_fields = ("content","error","user_agent")
    actions = ["export_to_csv","export_to_excel","clear_all_events"]

    def short_content(self, obj):
        return (obj.content or "")[:50]

    @admin.action(description="🧹 Clear ALL QREvents")
    def clear_all_events(self, request, queryset):
        total = QREvent.objects.count()
        if total == 0:
            self.message_user(request, "No events to clear.", level="warning")
            return
        QREvent.objects.all().delete()
        self.message_user(request, f"Cleared {total} events.")

    @admin.action(description="📤 Export Selected to CSV")
    def export_to_csv(self, request, queryset):
        if not queryset.exists():
            self.message_user(request, "No selection.", level="warning")
            return
        return self._export_csv(queryset)

    @admin.action(description="📈 Export Selected to Excel")
    def export_to_excel(self, request, queryset):
        if not queryset.exists():
            self.message_user(request, "No selection.", level="warning")
            return
        return self._export_excel(queryset)

    def _export_csv(self, qs):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = "attachment; filename=qr_events.csv"
        headers = ["ID","Kind","Success","Created At","Content","Image Format","Scale","EC Level","FG","BG","Duration (ms)","Source IP","User Agent"]
        w = csv.writer(response); w.writerow(headers)
        for e in qs:
            w.writerow([e.id,e.kind,e.success,e.created_at.strftime("%Y-%m-%d %H:%M"),e.content or "",e.image_format or "",e.scale,e.ec_level,e.fg_color,e.bg_color,e.duration_ms,e.source_ip or "",e.user_agent or ""])
        return response

    def _export_excel(self, qs):
        wb = Workbook(); ws = wb.active; ws.title = "QR Events"
        headers = ["ID","Kind","Success","Created At","Content","Image Format","Scale","EC Level","FG","BG","Duration (ms)","Source IP","User Agent"]
        ws.append(headers)
        for e in qs:
            ws.append([e.id,e.kind,"✅" if e.success else "❌",e.created_at.strftime("%Y-%m-%d %H:%M"),e.content or "",e.image_format or "",e.scale,e.ec_level,e.fg_color,e.bg_color,e.duration_ms,e.source_ip or "",e.user_agent or ""])
        for i, col in enumerate(ws.columns, 1):
            max_len = max((len(str(c.value)) for c in col if c.value), default=10)
            ws.column_dimensions[get_column_letter(i)].width = max_len + 2
        response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        response["Content-Disposition"] = "attachment; filename=qr_events.xlsx"
        wb.save(response); return response
