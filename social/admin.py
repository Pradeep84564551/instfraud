from django.contrib import admin
from .models import Post, Reel, Message


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('id', 'author', 'fraud_label', 'fraud_score', 'created_at')
    list_filter = ('fraud_label', 'created_at')
    search_fields = ('author__username', 'caption')


@admin.register(Reel)
class ReelAdmin(admin.ModelAdmin):
    list_display = ('id', 'author', 'created_at')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'sender', 'recipient', 'is_read', 'created_at')
    list_filter = ('is_read',)

# Register your models here.
