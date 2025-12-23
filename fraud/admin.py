from django.contrib import admin
from .models import FraudReport


@admin.register(FraudReport)
class FraudReportAdmin(admin.ModelAdmin):
    list_display = ('post', 'score', 'label', 'created_at')
    list_filter = ('label',)

# Register your models here.
