from django.db import models
from django.contrib.auth.models import User


class TimestampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Post(TimestampedModel):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    image = models.ImageField(upload_to='posts/')
    caption = models.TextField(blank=True)
    fraud_score = models.FloatField(default=0.0)
    fraud_label = models.CharField(max_length=20, default='safe')  # safe/medium/high

    def __str__(self):
        return f"Post({self.author.username}) #{self.pk}"


class Reel(TimestampedModel):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reels')
    video = models.FileField(upload_to='reels/')
    caption = models.CharField(max_length=255, blank=True)
    fraud_score = models.FloatField(default=0.0)
    fraud_label = models.CharField(max_length=20, default='safe')  # safe/medium/high

    def __str__(self):
        return f"Reel({self.author.username}) #{self.pk}"


class Message(TimestampedModel):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    body = models.TextField()
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"Msg {self.sender} -> {self.recipient}"

    @staticmethod
    def get_user_threads(user: User):
        return (
            Message.objects.filter(models.Q(sender=user) | models.Q(recipient=user))
            .select_related('sender', 'recipient')
            .order_by('-created_at')
        )


class Follow(TimestampedModel):
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='following')
    following = models.ForeignKey(User, on_delete=models.CASCADE, related_name='followers')

    class Meta:
        unique_together = ('follower', 'following')

    def __str__(self):
        return f"{self.follower.username} -> {self.following.username}"
