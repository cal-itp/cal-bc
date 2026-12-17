import pytest

from cal_bc.models.models.model import (
    Field,
    Group,
    Model,
    Row,
    Section,
    Subsection,
    Version,
)
from cal_bc.projects.models.project import Calculation, Project
from cal_bc.projects.templatetags.present_value import present_value


class TestPresentValue:
    @pytest.fixture
    def calculation(self, django_user_model) -> Calculation:
        model = Model.objects.create(name="Cal-B/C Test")
        version = Version.objects.create(model=model, name="1")
        section = Section.objects.create(name="Testing", code="1", version=version)
        subsection = Subsection.objects.create(name="Testing", code="A", section=section)
        group = Group.objects.create(name="Testing", subsection=subsection)
        row = Row.objects.create(name="Test Row", group=group)
        field = Field.objects.create(name="Test Field", cell="3) Test Locator!A56", row=row, unit="%")
        user = django_user_model.objects.create_user(username="caltrans")
        project = Project.objects.create(version=version, user=user)
        return Calculation.objects.create(project=project, field=field, value="4.5")

    def test_present_value(self, calculation):
        assert present_value(calculation) == "450.0 %"

    def test_present_value_no_decorate(self, calculation):
        assert present_value(calculation, decorate=False) == 450

    def test_present_value_given_none(self, calculation):
        calculation.value = None
        calculation.field.unit = ""
        assert present_value(calculation) == ""

    def test_non_numeric_value(self, calculation):
        calculation.value = "Anything else"
        calculation.field.unit = ""
        assert present_value(calculation) == "Anything else"

    def test_non_numeric_unit_value(self, calculation):
        calculation.value = "Anything else"
        calculation.field.unit = "months"
        assert present_value(calculation) == "Anything else"

    def test_numeric_unit_value(self, calculation):
        calculation.value = "3"
        calculation.field.unit = "years"
        assert present_value(calculation) == "3 years"

    def test_zero_dollar_value(self, calculation):
        calculation.value = "0.0"
        calculation.field.unit = "$"
        assert present_value(calculation) == "$0"

    def test_decimal_value(self, calculation):
        calculation.value = "55_333.50"
        calculation.field.unit = "$"
        assert present_value(calculation) == "$55,333.50"

    def test_empty_value(self, calculation):
        calculation.value = ""
        calculation.field.unit = ""
        assert present_value(calculation) == ""

    def test_na_error_value(self, calculation):
        calculation.value = "{'type': 'Error', 'kind': 'Na'}"
        calculation.field.unit = "$"
        assert present_value(calculation) == "N/A"

    def test_div_error_value(self, calculation):
        calculation.value = "{'type': 'Error', 'kind': 'Div'}"
        calculation.field.unit = "$"
        assert present_value(calculation) == "DIV/0"

    def test_error_value(self, calculation):
        calculation.value = "{'type': 'Error', 'kind': 'Oops'}"
        calculation.field.unit = "$"
        assert present_value(calculation) == "Oops"
