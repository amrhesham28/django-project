from django import template

register = template.Library()


@register.filter
def book_status(book):
    """Returns availability status of a book."""
    if book.available_copies > 0:
        return "Available"
    return "Fully Borrowed"


@register.filter
def star_range(value):
    """Returns a range for star display. Usage: {% for i in book.average_rating|star_range %}"""
    try:
        return range(int(value))
    except (ValueError, TypeError):
        return range(0)


@register.filter
def empty_star_range(value):
    """Returns range for empty stars."""
    try:
        return range(5 - int(value))
    except (ValueError, TypeError):
        return range(5)
