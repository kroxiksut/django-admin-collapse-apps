from django.conf import settings
from django.db import models


class Report(models.Model):
    title = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ["title"]

    def __str__(self) -> str:
        return self.title


class ReportSnapshot(models.Model):
    report = models.ForeignKey(Report, on_delete=models.CASCADE)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    summary = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.report.slug} snapshot"
