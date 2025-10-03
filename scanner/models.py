from django.db import models

from django.contrib.auth import get_user_model

User = get_user_model()

class QREvent(models.Model):
    TYPE_CHOICES = (('GENERATE', 'Generate'), ('SCAN', 'Scan'))
    kind = models.CharField(max_length=10, choices=TYPE_CHOICES)
    content = models.TextField(blank=True)
    success = models.BooleanField(default=True)
    error = models.TextField(blank=True)

    image_path = models.CharField(max_length=300, blank=True)
    image_format = models.CharField(max_length=10, blank=True)

    fg_color = models.CharField(max_length=20, default='#000000')
    bg_color = models.CharField(max_length=20, default='#ffffff')
    scale = models.PositiveIntegerField(default=8)
    border = models.PositiveIntegerField(default=4)
    ec_level = models.CharField(max_length=1, default='M')
    logo = models.BooleanField(default=False)

    created_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    duration_ms = models.PositiveIntegerField(default=0)
    source_ip = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.kind} @ {self.created_at:%Y-%m-%d %H:%M}"
