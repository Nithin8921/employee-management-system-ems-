from django.db import models

# Create your models here.

class Forms(models.Model):
    form_name = models.CharField(max_length=100)
    form_description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.form_name

    class Meta:
        db_table = 'forms_master'
        verbose_name = 'Form'
        verbose_name_plural = 'Forms'

class FormField(models.Model):
    form = models.ForeignKey(Forms, on_delete=models.CASCADE, related_name='fields')
    field_name = models.CharField(max_length=100)
    field_type = models.CharField(max_length=50)
    is_required = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.field_name} ({self.field_type})"

    class Meta:
        db_table = 'form_fields_master'
        verbose_name = 'Form Field'
        verbose_name_plural = 'Form Fields'