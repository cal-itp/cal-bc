import re

from django.core.exceptions import ValidationError
from django.forms import ModelForm
from django.utils.translation import gettext as _

from cal_bc.models.models.model import Choice, Field, Group, Subsection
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


# class GroupForm(ModelForm):
#     class Meta:
#         model = Group
#         fields = "__all__"
#         error_messages = {
#             "__all__": {
#                 "unique": _("GroupForm Duplicated cell; it must be unique within the group."),
#             },
#         }

#     def clean(self):
#         print(f"*** GroupForm clean self {vars(self)}")
#         print(f"*** GroupForm clean instance {vars(self.instance)}")
#         # print(f"*** GroupForm clean data {vars(self.data)}")
#         # print(f"**** GroupForm clean self initial {self.initial}")
#         cleaned_data = super().clean()
#         print(f"*** GroupForm cleaned_data {cleaned_data}")

#         # cell_values = set()
#         # for form in self.forms:
#         #     if self.can_delete and self._should_delete_form(form):
#         #         continue
                
#         #     cell = form.cleaned_data.get('cell')
#         #     if cell:
#         #         if cell in cell_values:
#         #             form.add_error("cell", "Duplicated cell value within the group.")
#         #         cell_values.add(cell)

class FieldForm(ModelForm):
    class Meta:
        model = Field
        fields = "__all__"
    # def clean(self):
    # #     print(f"*** FieldForm clean {self}")
    #     # print(f"*** FieldForm clean data {self.data}")
    #     # print(f"*** FieldForm clean {self.data}")
    #     cleaned_data = super().clean()
    #     print(f"*** FieldForm cleaned_data {cleaned_data}")

    #     # cell_values = set()
    #     # for form in self.forms:
    #     #     if self.can_delete and self._should_delete_form(form):
    #     #         continue
                
    #     #     cell = form.cleaned_data.get('cell')
    #     #     if cell:
    #     #         if cell in cell_values:
    #     #             form.add_error("cell", "Duplicated cell value within the group.")
    #     #         cell_values.add(cell)
    # def validate_unique(self):
    #     print(f"***** FieldForm validate_unique")
    #     try:
    #         super().validate_unique()
    #     except ValidationError as e:
    #         print(f"***** FieldForm validate_unique error {e}")
    #         if "__all__" in e.error_dict:
    #             for err in e.error_dict["__all__"]:
    #                 print(f"***** FieldForm validate_unique error err {err}")
    #                 if err.code == "unique_cell_per_group":
    #                     raise ValidationError({"cell": err})
    #         raise

    def clean_cell(self):
        cleaned_data = super().clean()
        # print(f"********* clean_cell self {vars(self)}")
        print(f"********* clean_cell self initial {self.initial}")
        # print(f"********* clean_cell self error_class {vars(self.error_class)}")
        # 'initial': {'row': 474, 'name': 'State', 'cell': '1) Project Information!E2', 'position': 0, 'unit': '', 'display_type': 1, 'group': 186}, 'error_class': <class 'django.forms.utils.ErrorList'>,
        subsection = Subsection.objects.get(id=self.data.get('subsection'))
        if subsection and not hasattr(subsection.section.version, "versionfile"):
            raise ValidationError(_("No Workbook found. Please go to Version page, click on Save to download the file."))

        version_file = subsection.section.version.versionfile
        cell_value = cleaned_data.get("cell")

        match cell_value.count("!"):
            case 0:
                if not version_file.versionfilenamedcell_set.exists():
                    raise ValidationError(_("No Named Cells found. Please go to Version page, click on Save to load the file details."))
                
                if cell_value not in list(version_file.versionfilenamedcell_set.all().values_list('name', flat=True)):
                    raise ValidationError(_("Invalid Named Cell."))
            case 1:
                if not version_file.versionfilesheet_set.exists():
                    raise ValidationError(_("No Sheet Names found. Please go to Version page, click on Save to load the file details."))
                
                sheet, cell = cell_value.split("!")
                if sheet not in list(version_file.versionfilesheet_set.all().values_list('name', flat=True)):
                   raise ValidationError(_("Invalid Sheet Name. Check the name you entered before the exclamation point."))
                if not bool(re.match(r"^[A-Za-z]+\d+$", cell)):
                    raise ValidationError(_("Invalid Column and Row definition. Check the value you entered after the exclamation point."))
            case _:
                raise ValidationError(_("Only one exclamation point is allowed in the cell address."))
        
        return cell_value

    # def save(**kwargs):
    #     print(f"********* form save")
    #     try:
    #         result = super().save(**kwargs)
    #     except IntegrityError as err:
    #         print(f"********* err {err}")
    #         if str(err) == "Duplicated cell; it must be unique within the group.":
    #             raise IntegrityError({"cell", _("Duplicated cell; it must be unique within the group.")})
    #         raise
    #     else:
    #         return result
