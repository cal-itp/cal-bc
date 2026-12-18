from decimal import Decimal

from cal_bc.projects.utils.percentage import to_decimal, to_percentage


class TestPercentage:
    def test_to_percentage(self):
        assert to_percentage("0.28") == Decimal(28)

    def test_to_percentage_given_integer(self):
        assert to_percentage(5) == Decimal(500)

    def test_to_percentage_given_none(self):
        assert to_percentage(None) == None

    def test_to_percentage_given_word(self):
        assert to_percentage("forty") == "forty"

    def test_to_percentage_with_fraction(self):
        assert to_percentage("0.12025") == Decimal('12.025')

    def test_to_decimal(self):
        assert to_decimal("300") == 3

    def test_to_decimal_given_integer(self):
        assert to_decimal(12) == Decimal('0.12')

    def test_to_decimal_given_none(self):
        assert to_decimal(None) == None

    def test_to_decimal_given_word(self):
        assert to_decimal("forty") == "forty"

    def test_to_decimal_with_many_decimal_places(self):
        assert to_decimal("24.002") == Decimal('0.24002')
