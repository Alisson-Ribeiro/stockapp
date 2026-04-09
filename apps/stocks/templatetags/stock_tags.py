from django import template

register = template.Library()


@register.filter
def dict_get(d, key):
    """Retorna d[key] ou None. Usado nos templates como {{ dict|dict_get:key }}."""
    return d.get(key)
