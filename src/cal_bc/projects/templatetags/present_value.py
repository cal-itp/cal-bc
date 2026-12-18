import ast
from decimal import Decimal

from django import template
from django.contrib.humanize.templatetags.humanize import intcomma
from django.template.defaultfilters import floatformat

from cal_bc.projects.models.project import Calculation
from cal_bc.projects.utils.percentage import to_percentage

register = template.Library()

class CalculationValue:
    def __init__(self, calculation: Calculation, decorate=True, is_summary=False):
        self.calculation = calculation
        self.decorate = decorate
        self.is_summary = is_summary

    def decorate_value(self, value: str|Decimal):
        if not self.decorate:
            return value

        unit = self.calculation.field.unit

        if unit == "$":
            return f"${value}"
        elif unit:
            return f"{value} {unit}"
        else:
            return value

class ExceptionCalculationValue(CalculationValue):
    def parse(self):
        try:
            return ast.literal_eval(self.calculation.value)
        except (SyntaxError, ValueError):
            return False

    def is_valid(self):
        parsed_value = self.parse()

        return bool(parsed_value and type(parsed_value) is dict)

    def presentation(self):
        parsed_value = self.parse()
        message_kind = parsed_value.get("kind")
        message = message_kind
        is_error = parsed_value.get("type") == "Error"

        if is_error and message_kind.lower() == "div":
            message = "DIV/0"
        elif is_error and message_kind.lower() == "na":
            message = "N/A"

        return message


class PercentageCalculationValue(CalculationValue):
    def parse(self):
        return to_percentage(self.calculation.value)

    def is_valid(self):
        return hasattr(self.calculation, 'field') and self.calculation.field.unit == "%"

    def presentation(self):
        value = self.parse()

        if self.is_summary:
            value = intcomma(floatformat(value, -2))

        return self.decorate_value(value)


class NumericCalculationValue(CalculationValue):
    def parse(self):
        try:
            return float(self.calculation.value)
        except (ValueError, TypeError):
            return False

    def is_valid(self):
        parsed_value = self.parse()

        return bool(parsed_value) or (parsed_value == 0 and parsed_value is not False)

    def presentation(self):
        parsed_value = self.parse()

        return self.decorate_value(intcomma(floatformat(parsed_value, -2)))


class UnknownCalculationValue(CalculationValue):
    def presentation(self):
        if self.calculation.value is None:
            return ""

        return self.calculation.value


@register.simple_tag
def present_value(calculation: Calculation, decorate=True, is_summary=None):
    if not hasattr(calculation, 'value'):
        return calculation

    calculation_value_klass = next(filter(
        lambda klass: klass(calculation).is_valid(),
        [ExceptionCalculationValue, PercentageCalculationValue, NumericCalculationValue]
    ), UnknownCalculationValue)

    return calculation_value_klass(calculation, decorate, is_summary).presentation()
