from django.core.exceptions import ValidationError
from django.db import models
from django.db.models.functions import Lower
from django_prose_editor.fields import ProseEditorField
from taggit.managers import TaggableManager


class Model(models.Model):
    name = models.CharField(null=False, blank=False, db_index=True)
    description = models.CharField(blank=True)
    tags = TaggableManager(ordering=["name"])

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def latest_version(self):
        versions = list(self.version_set.all())
        return versions[-1] if len(versions) > 0 else None


class Version(models.Model):
    model = models.ForeignKey(Model, null=False, on_delete=models.CASCADE)
    name = models.CharField(null=False, blank=False, db_index=True)
    url = models.CharField(null=False, blank=False)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def has_form_link(self):
        return Subsection.objects.filter(section__in=self.section_set.all()).exists()


class VersionFile(models.Model):
    version = models.OneToOneField(Version, on_delete=models.CASCADE, unique=True)
    file = models.FileField(null=False, blank=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["version"], name="unique_version"),
        ]

    def __str__(self) -> str:
        return f"VersionFile #{self.pk}"


class VersionFileSheet(models.Model):
    version_file = models.ForeignKey(VersionFile, null=False, on_delete=models.CASCADE)
    name = models.CharField(null=False, blank=False, db_index=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Sheet"
        verbose_name_plural = "Sheets"
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "version_file",
                    "name",
                ],
                name="unique_version_file_sheet_name",
            ),
        ]

    def __str__(self):
        return self.name


class VersionFileNamedCell(models.Model):
    version_file = models.ForeignKey(VersionFile, null=False, on_delete=models.CASCADE)
    name = models.CharField(null=False, blank=False, db_index=True)
    cell = models.CharField(null=False)

    class Meta:
        ordering = ["name"]
        verbose_name = "Named Cell"
        verbose_name_plural = "Named Cells"
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "version_file",
                    "name",
                ],
                name="unique_version_file_named_cell",
            ),
        ]
        
    def __str__(self):
        return self.name

        
class Section(models.Model):
    version = models.ForeignKey(Version, null=False, on_delete=models.CASCADE)
    name = models.CharField(null=False, blank=False, db_index=True)
    code = models.CharField(null=False, blank=False, db_index=True)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} - {self.name}"

    @property
    def next_section(self):
        return self.version.section_set.filter(code__gt=self.code).first()

    @property
    def previous_section(self):
        return self.version.section_set.filter(code__lt=self.code).last()


class Subsection(models.Model):
    section = models.ForeignKey(Section, null=False, on_delete=models.CASCADE)
    name = models.CharField(null=False, blank=False, db_index=True)
    code = models.CharField(null=False, blank=False, db_index=True)
    description = models.CharField(blank=True)
    guide = ProseEditorField(
        null=True,
        blank=True,
        sanitize=True,
        extensions={
            "Bold": True,
            "Italic": True,
            "Heading": {"levels": [1, 2, 3]},
            "BulletList": True,
            "ListItem": True,
            "Link": True,
        },
    )

    class Meta:
        ordering = ["section__code", "code"]

    def __str__(self):
        return f"{self.code} - {self.name}"

    @property
    def next_subsection(self):
        query = self.section.subsection_set.filter(code__gt=self.code)
        if not query.exists() and self.section.next_section:
            query = self.section.next_section.subsection_set
        return query.first()

    @property
    def previous_subsection(self):
        query = self.section.subsection_set.filter(code__lt=self.code)
        if not query.exists() and self.section.previous_section:
            query = self.section.previous_section.subsection_set
        return query.last()

    @property
    def read_only(self):
        return Field.objects.filter(
            row__group__id__in=self.group_set.exclude(is_summary=True)
        ).exclude(display_type=FieldDisplayType.READ_ONLY).count() == 0


class GroupManager(models.Manager):
    def summary(self):
        return self.filter(is_summary=True)

    def non_summary(self):
        return self.filter(is_summary=False)


class Group(models.Model):
    subsection = models.ForeignKey(Subsection, null=False, on_delete=models.CASCADE)
    name = models.CharField(null=False, blank=False, db_index=True)
    description = models.CharField(blank=True)
    guide = ProseEditorField(
        null=True,
        blank=True,
        sanitize=True,
        extensions={
            "Bold": True,
            "Italic": True,
            "Heading": {"levels": [1, 2, 3]},
            "BulletList": True,
            "ListItem": True,
            "Link": True,
        },
    )
    position = models.PositiveIntegerField(default=0, null=False, db_index=True)
    is_summary = models.BooleanField(default=False, db_index=True)

    objects = GroupManager()

    class Meta:
        ordering = ["position"]

    def __str__(self):
        return f"{self.position + 1!s} - {self.name}"


class RowManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().fetch_mode(models.FETCH_RAISE)

    def table(self):
        return self.filter(
            id__in=Row.objects.filter(
                field__column__column_group__in=ColumnGroup.objects.all()
            )
        )

    def non_table(self):
        return self.exclude(
            id__in=Row.objects.filter(
                field__column__column_group__in=ColumnGroup.objects.all()
            )
        )


class Row(models.Model):
    group = models.ForeignKey(Group, null=False, on_delete=models.CASCADE)
    name = models.CharField(blank=True)
    position = models.PositiveIntegerField(default=0, null=False, db_index=True)
    guide = ProseEditorField(
        null=True,
        blank=True,
        sanitize=True,
        extensions={
            "Bold": True,
            "Italic": True,
            "Heading": {"levels": [1, 2, 3]},
            "BulletList": True,
            "ListItem": True,
            "Link": True,
        },
    )

    objects = RowManager()

    class Meta:
        ordering = ["position"]

    def __str__(self):
        return f"{self.position + 1!s} - {self.name}" if self.name else f"{self.position + 1!s}"


class ColumnGroup(models.Model):
    group = models.ForeignKey(Group, null=False, on_delete=models.CASCADE)
    name = models.CharField(blank=True)
    position = models.PositiveIntegerField(default=0, null=False, db_index=True)

    class Meta:
        ordering = ["position"]

    def __str__(self):
        return f"Column Group: {self.position + 1!s} - {self.name}" if self.name else f"Column Group {self.position + 1!s}"


class Column(models.Model):
    column_group = models.ForeignKey(ColumnGroup, null=False, on_delete=models.CASCADE)
    name = models.CharField(null=False, blank=False)
    position = models.PositiveIntegerField(default=0, null=False, db_index=True)

    class Meta:
        ordering = ["position"]

    def __str__(self):
        return f"{self.position + 1!s} - {self.name}"


class FieldColumn(models.Model):
    field = models.OneToOneField("Field", on_delete=models.CASCADE)
    column = models.ForeignKey("Column", on_delete=models.CASCADE)

    class Meta:
        indexes = [
            models.Index(fields=['field', 'column'], name='field_column_idx')
        ]

    def __str__(self):
        return f"Field: {self.field.name} - Column: {self.column.name}"


class FieldRange(models.Model):
    field = models.OneToOneField("Field", on_delete=models.CASCADE)
    min_value = models.IntegerField(default=0, null=False)
    max_value = models.IntegerField(null=False)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(max_value__gt=models.F('min_value')),
                name='max_value_greater_than_min_value'
            ),
        ]

    def __str__(self):
        return f"{self.min_value!s} to {self.max_value!s}"


class FieldDisplayType(models.IntegerChoices):
    REQUIRED = 1, "Required"
    NOT_REQUIRED = 2, "Not Required"
    READ_ONLY = 3, "Read-Only"


class FieldManager(models.Manager):
    def non_summary(self):
        return self.filter(row__group__is_summary=False)

    def input(self):
        return  self.non_summary().exclude(display_type=FieldDisplayType.READ_ONLY)

    def required(self):
        return self.non_summary().filter(display_type=FieldDisplayType.REQUIRED)


class Field(models.Model):
    row = models.ForeignKey(Row, null=False, on_delete=models.CASCADE)
    column = models.ManyToManyField(Column, through="FieldColumn")
    name = models.CharField(null=False, blank=False)
    cell = models.CharField(null=False)
    position = models.PositiveIntegerField(default=0, null=False, db_index=True)
    unit = models.CharField(blank=True)
    display_type = models.IntegerField(choices=FieldDisplayType.choices, null=False, default=FieldDisplayType.NOT_REQUIRED, db_index=True)
    group = models.ForeignKey(Group, null=False, on_delete=models.CASCADE) #, editable=False
    objects = FieldManager()

    class Meta:
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(
                "group",
                Lower("cell"),
                name="unique_cell_per_group",
                violation_error_code="duplicated_cell",
                violation_error_message="Duplicated cell; it must be unique within the group.",
            )
        ]

    def __str__(self):
        return f"{self.position + 1!s} - {self.name} ({self.unit})" if self.unit else f"{self.position + 1!s} - {self.name}"

    def save(self, *args, **kwargs):
        self.full_clean()
        self.group_id = self.row.group_id
        super().save(*args, **kwargs)
    # def validate_unique(exclude=None):
    #     exists = Field.objects.filter(cell__iexact=self.cell, row__group_id=self.row.group_id).exclude(id=self.id).exists()
    #     if exists:
    #         raise ValidationError({"cell": "Model Save Duplicated cell; it must be unique within the group."})

    @property
    def required(self):
        return (self.display_type == FieldDisplayType.REQUIRED and self.row.group.is_summary == False)

    @property
    def read_only(self):
        return self.display_type == FieldDisplayType.READ_ONLY or self.row.group.is_summary == True

    def selected_choice(self):
        choice = Choice.objects.selected().filter(choice_group__field=self).first()
        return choice.value if choice else ""

    def clean(self):
        print("******* Field model clean")
        super().clean()
        exists = Field.objects.filter(cell__iexact=self.cell, row__group_id=self.row.group_id).exclude(id=self.id).exists()
        if exists:
            raise ValidationError({"cell": "Model Save Duplicated cell; it must be unique within the group."})


class ChoiceGroup(models.Model):
    field = models.ForeignKey(Field, null=False, on_delete=models.CASCADE)
    name = models.CharField(blank=True)
    position = models.PositiveIntegerField(default=0, null=False, db_index=True)

    class Meta:
        ordering = ["position"]

    def __str__(self):
        return f"Choice Group: {self.position + 1!s} - {self.name}" if self.name else f"Choice Group {self.position + 1!s}"


class ChoiceManager(models.Manager):
    def selected(self):
        return self.filter(is_selected=True)


class Choice(models.Model):
    choice_group = models.ForeignKey(ChoiceGroup, null=False, on_delete=models.CASCADE)
    name = models.CharField(null=False, blank=False)
    value = models.CharField(null=False, blank=False)
    position = models.PositiveIntegerField(default=0, null=False, db_index=True)
    is_selected = models.BooleanField(default=False, db_index=True)

    objects = ChoiceManager()

    class Meta:
        ordering = ["position"]

    def __str__(self):
        return f"{self.position + 1!s} - {self.name}"
