from django import template

register = template.Library()

@register.filter
def alert_color(event_type):
    colors = {
        'meeting': 'text-blue-600',
        'health': 'text-green-600',
        'education': 'text-purple-600',
        'emergency': 'text-red-600'
    }
    return colors.get(event_type, '')

@register.filter
def alert_border(event_type):
    colors = {
        'meeting': 'border-blue-500',
        'health': 'border-green-500',
        'education': 'border-purple-500',
        'emergency': 'border-red-500'
    }
    return colors.get(event_type, '')
