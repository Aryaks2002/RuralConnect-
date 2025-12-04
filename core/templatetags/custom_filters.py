from django import template

register = template.Library()

@register.filter(name='addclass')
def addclass(field, css_class):
    """Add a CSS class to a form field."""
    return field.as_widget(attrs={"class": css_class})

@register.filter(name='div')
def div(value, arg):
    try:
        return float(value) / float(arg)
    except (ValueError, ZeroDivisionError):
        return 0
        
@register.filter(name='multiply')
def multiply(value, arg):
    try:
        return float(value) * float(arg)
    except ValueError:
        return 0

@register.filter(name='percentage')
def percentage(value, total):
    try:
        if float(total) == 0:
            return 0
        return (float(value) / float(total)) * 100
    except (ValueError, ZeroDivisionError):
        return 0

@register.filter(name='get_item')
def get_item(dictionary, key):
    """Gets an item from a dictionary using bracket notation."""
    return dictionary.get(key, '')

@register.filter(name='split')
def split(value, delimiter=None):
    """Split a string into a list based on the provided delimiter"""
    return value.split(delimiter)
