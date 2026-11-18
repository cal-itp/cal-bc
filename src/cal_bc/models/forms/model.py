import re

from django.core.exceptions import ValidationError
from django.forms import ModelForm
from django.utils.translation import gettext as _

from cal_bc.models.models.model import Choice, Subsection
from cal_bc.models.tasks import refresh_version_file_details, update_version_file
from cal_bc.projects.models.project import Project


class ProjectForm(ModelForm):
    class Meta:
        model = Project
        fields = ["version", "user"]

        labels = {
            "version": _("Model Version"),
            "user": _("User"),
        }


class ChoiceForm(ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['value'].strip = False

    class Meta:
        model = Choice
        fields = ["name", "value", "is_selected", "position"]


class FieldForm(ModelForm):
    def clean_cell(self):
        cleaned_data = super().clean()
        subsection = Subsection.objects.get(id=self.data.get('subsection'))
        if subsection and not hasattr(subsection.section.version, "versionfile"):
            update_version_file.enqueue(subsection.section.version.pk)
            subsection.section.version.refresh_from_db()

        version_file = subsection.section.version.versionfile
        cell_value = cleaned_data.get("cell")

        match cell_value.count("!"):
            case 0:
                if not version_file.versionfilenamedcell_set.exists():
                    refresh_version_file_details.enqueue(version_file.pk)

                if cell_value not in list(version_file.versionfilenamedcell_set.all().values_list('name', flat=True)):
                    raise ValidationError(_("Invalid Named Cell."))
            case 1:
                if not version_file.versionfilesheet_set.exists():
                    refresh_version_file_details.enqueue(version_file.pk)
                
                sheet, cell = cell_value.split("!")
                if sheet not in list(version_file.versionfilesheet_set.all().values_list('name', flat=True)):
                   raise ValidationError(_("Invalid Sheet Name. Check the name you entered before the exclamation point."))
                if not bool(re.match(r"^[A-Za-z]+\d+$", cell)):
                    raise ValidationError(_("Invalid Column and Row definition. Check the value you entered after the exclamation point."))
            case _:
                raise ValidationError(_("Only one exclamation point is allowed in the cell address."))
        
        return cell_value
