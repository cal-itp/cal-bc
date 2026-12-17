from decimal import Decimal


def is_number(value):
    if value is None:
        return False
    try:
        float(value)
        return True
    except ValueError:
        return False

def to_percentage(value):
    if is_number(value):
        return Decimal(value) * 100
    return value

def to_decimal(value):
    if is_number(value):
        return Decimal(value) / 100
    return value
