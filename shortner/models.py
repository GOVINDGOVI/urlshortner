from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class URL(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='urls')
    title = models.CharField(max_length=255)
    original_url = models.URLField()
    short_code = models.CharField(max_length=20, unique=True, db_index=True)
    created_at = models.DateTimeField(default=timezone.now)
    clicks = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.title} ({self.short_code})"
