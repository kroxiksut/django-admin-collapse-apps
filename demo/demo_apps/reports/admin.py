from django.contrib import admin

from .models import Report, ReportSnapshot

admin.site.register(Report)
admin.site.register(ReportSnapshot)
