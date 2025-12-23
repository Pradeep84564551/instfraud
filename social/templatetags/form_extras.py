from django import template

register = template.Library()


@register.filter
def add_class(field, css):
    return field.as_widget(attrs={**field.field.widget.attrs, 'class': css})


@register.filter
def chat_partner(message, user):
    try:
        return message.recipient if message.sender_id == user.id else message.sender
    except Exception:
        return None


@register.filter
def align_class(message, user):
    try:
        return 'justify-content-end' if message.sender_id == user.id else 'justify-content-start'
    except Exception:
        return 'justify-content-start'


@register.filter
def bubble_class(message, user):
    try:
        return 'bg-primary text-white' if message.sender_id == user.id else 'bg-light'
    except Exception:
        return 'bg-light'

