from django.db import models
from forms.models import Forms
import json

# Create your models here.

class Employee(models.Model):
    empcode = models.CharField(max_length=20, unique=True)
    firstname = models.CharField(max_length=50)
    middlename = models.CharField(max_length=50, blank=True, null=True)
    lastname = models.CharField(max_length=50, blank=True, null=True)
    gender = models.CharField(max_length=10, blank=True, null=True) 
    employeeaddress = models.TextField(blank=True, null=True)
    date_of_joining = models.DateField(blank=True, null=True)
    designation = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    employee_mobile = models.CharField(max_length=15, blank=True, null=True)    
    employee_age = models.IntegerField(blank=True, null=True)

    def __str__(self):
        return f"{self.empcode} - {self.firstname} {self.lastname}"
    class Meta:
        db_table = 'employee_master'
        verbose_name = 'Employee'
        verbose_name_plural = 'Employees'


class EmployeeFormData(models.Model):
    """Store form field data for employees"""
    employee = models.OneToOneField(Employee, on_delete=models.CASCADE, related_name='form_data')
    form = models.ForeignKey(Forms, on_delete=models.PROTECT)
    form_data = models.JSONField(default=dict)  # Store field values as JSON
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.employee.empcode} - {self.form.form_name}"

    class Meta:
        db_table = 'employee_form_data'
        verbose_name = 'Employee Form Data'
        verbose_name_plural = 'Employee Form Data'
    
