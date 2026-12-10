from typing import Any

from django.forms import (
    CheckboxInput,
    ModelForm,
    NullBooleanField,
)
from django.utils.translation import gettext as _
from nested_admin.formsets import NestedInlineFormSet

from cal_bc.models.models.model import Choice
from cal_bc.projects.models.project import Project


class ProjectForm(ModelForm):
    class Meta:
        model = Project
        fields = ["version", "user"]

        labels = {
            "version": _("Model Version"),
            "user": _("User"),
        }


class RadioCheckboxInput(CheckboxInput):
    class Media:
        js = ("scripts/models/widgets/radio_select.js",)

    input_type = "radio"

    def __init__(
        self, group: str, field_name: str, attrs: dict[str, Any] | None = None
    ) -> None:
        attrs = dict(attrs or {})
        classes = [attrs.get("class", "")]
        attrs["class"] = " ".join(name for name in classes if name)
        attrs["data-radio-select-group"] = group
        super().__init__(attrs=attrs)


class ChoiceFormSet(NestedInlineFormSet):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.field_id = None

        if "instance" in kwargs and kwargs["instance"] is not None:
            self.field_id = kwargs["instance"].field_id

    def get_form_kwargs(self, index) -> dict[str, Any]:
        kwargs = super().get_form_kwargs(index)
        kwargs["field_id"] = self.field_id
        return kwargs


class ChoiceForm(ModelForm):
    def __init__(self, *args, field_id, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["value"].strip = False
        self.fields["is_selected"] = NullBooleanField(widget=RadioCheckboxInput(group=f"field_{field_id}", field_name="is_selected"))

    class Meta:
        model = Choice
        fields = ["name", "value", "is_selected", "position"]
