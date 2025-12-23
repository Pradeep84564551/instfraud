from django.db import models
from django.contrib.auth.models import User


class FraudReport(models.Model):
    post = models.OneToOneField('social.Post', on_delete=models.CASCADE, related_name='fraud_report')
    score = models.FloatField(default=0.0)
    label = models.CharField(max_length=20, default='safe')
    details = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"FraudReport(post={self.post_id}, score={self.score})"

# Create your models here.
