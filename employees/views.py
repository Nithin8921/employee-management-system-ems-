from django.shortcuts import render
from django.views.generic import TemplateView, View
from django.http import JsonResponse
from django.db.models import Q
from .models import Employee, EmployeeFormData
from forms.models import Forms, FormField
import json

# Create your views here.


class Employeeview(TemplateView):
    template_name = 'employees.html'

    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['forms'] = Forms.objects.all()
        return context


class GetFormFieldsForEmployeeView(View):
    """Get form fields for employee form"""
    
    def get(self, request, *args, **kwargs):
        form_id = request.GET.get('form_id')
        
        if not form_id:
            return JsonResponse({'status': 0, 'message': 'Form ID is required.'})
        
        try:
            form = Forms.objects.get(id=form_id)
            fields = FormField.objects.filter(form_id=form_id).values(
                'id', 'field_name', 'field_type', 'is_required'
            )
            return JsonResponse({
                'status': 1,
                'form': {'id': form.id, 'name': form.form_name},
                'fields': list(fields)
            })
        except Forms.DoesNotExist:
            return JsonResponse({'status': 0, 'message': 'Form not found.'})


class SaveEmployeeMaster(View):

    def post(self, request, *args, **kwargs):
        try:
            data = json.loads(request.body) if request.body else {}
            if not data:
                data = request.POST.dict()
            
            employee_name = data.get('employee_name') or request.POST.get('employee_name')
            employee_middle_name = data.get('employee_middle_name') or request.POST.get('employee_middle_name')
            employee_last_name = data.get('employee_last_name') or request.POST.get('employee_last_name')
            employee_username = data.get('employee_username') or request.POST.get('employee_username')
            employee_address = data.get('employee_address') or request.POST.get('employee_address')
            employee_age = data.get('employee_age') or request.POST.get('employee_age')
            employee_date_of_joining = data.get('employee_date_of_joining') or request.POST.get('employee_date_of_joining')
            employee_designation = data.get('employee_designation') or request.POST.get('employee_designation')
            employee_gender = data.get('employee_gender') or request.POST.get('employee_gender')
            employee_phone = data.get('employee_phone') or request.POST.get('employee_phone')
            form_id = data.get('form_id') or request.POST.get('form_id')
            form_fields_data = data.get('form_fields_data', {})

            if not all([employee_name, employee_username]):
                return JsonResponse({'status': 0, 'message': 'Employee name and ID are required.'})

            # Create employee
            employee = Employee.objects.create(
                firstname=employee_name,
                middlename=employee_middle_name,
                lastname=employee_last_name,
                empcode=employee_username,
                employeeaddress=employee_address,
                employee_age=employee_age,
                date_of_joining=employee_date_of_joining,
                designation=employee_designation,
                gender=employee_gender,
                employee_mobile=employee_phone
            )

            # Save form data if form is selected
            if form_id:
                try:
                    form = Forms.objects.get(id=form_id)
                    EmployeeFormData.objects.create(
                        employee=employee,
                        form=form,
                        form_data=form_fields_data
                    )
                except Forms.DoesNotExist:
                    pass

            return JsonResponse({
                'status': 1,
                'message': 'Employee created successfully.',
                'employee_id': employee.id
            })

        except Exception as e:
            return JsonResponse({'status': 0, 'message': f'Error: {str(e)}'})


class GetEmployeeListView(View):
    """Get all employees with their form data"""
    
    def get(self, request, *args, **kwargs):
        try:
            employees = Employee.objects.all().select_related('form_data__form').values(
                'id', 'empcode', 'firstname', 'middlename', 'lastname', 
                'created_at', 'designation', 'gender'
            ).order_by('-created_at')
            
            employees_list = []
            for emp in employees:
                try:
                    form_data = EmployeeFormData.objects.get(employee_id=emp['id'])
                    form_name = form_data.form.form_name
                except EmployeeFormData.DoesNotExist:
                    form_name = 'No Form'
                
                emp['form_name'] = form_name
                employees_list.append(emp)
            
            return JsonResponse({'status': 1, 'employees': employees_list})
        except Exception as e:
            return JsonResponse({'status': 0, 'message': f'Error: {str(e)}'})


class GetEmployeeListDataTableView(View):
    """Get employees data for DataTable"""
    
    def post(self, request, *args, **kwargs):
        try:
            # DataTable parameters
            draw = request.POST.get('draw', 1)
            start = int(request.POST.get('start', 0))
            length = int(request.POST.get('length', 10))
            search_value = request.POST.get('search[value]', '')
            
            # Get all employees
            employees_query = Employee.objects.all().select_related('form_data__form')
            
            # Apply search filter
            if search_value:
                employees_query = employees_query.filter(
                    Q(firstname__icontains=search_value) |
                    Q(middlename__icontains=search_value) |
                    Q(lastname__icontains=search_value) |
                    Q(empcode__icontains=search_value) |
                    Q(designation__icontains=search_value)
                )
            
            # Get total count before pagination
            total_records = Employee.objects.count()
            filtered_records = employees_query.count()
            
            # Apply sorting
            employees_query = employees_query.order_by('-created_at')
            
            # Apply pagination
            employees_list = employees_query[start:start + length]
            
            # Format data for DataTable
            data = []
            for emp in employees_list:
                try:
                    form_data = EmployeeFormData.objects.get(employee=emp)
                    form_name = form_data.form.form_name
                except EmployeeFormData.DoesNotExist:
                    form_name = 'No Form'
                
                full_name = emp.firstname
                if emp.middlename:
                    full_name += f' {emp.middlename}'
                full_name += f' {emp.lastname}'
                
                created_date = emp.created_at.strftime('%Y-%m-%d')
                
                data.append([
                    emp.id,
                    full_name,
                    emp.empcode,
                    emp.designation or '-',
                    form_name,
                    created_date,
                    emp.id  # ID for actions
                ])
            
            return JsonResponse({
                'draw': draw,
                'recordsTotal': total_records,
                'recordsFiltered': filtered_records,
                'data': data
            })
        except Exception as e:
            return JsonResponse({
                'draw': request.POST.get('draw', 1),
                'recordsTotal': 0,
                'recordsFiltered': 0,
                'data': [],
                'error': str(e)
            })


class GetEmployeeDetailView(View):
    """Get detailed info for a single employee"""
    
    def get(self, request, *args, **kwargs):
        employee_id = request.GET.get('employee_id')
        
        if not employee_id:
            return JsonResponse({'status': 0, 'message': 'Employee ID is required.'})
        
        try:
            employee = Employee.objects.get(id=employee_id)
            form_data_obj = EmployeeFormData.objects.get(employee=employee)
            
            employee_data = {
                'id': employee.id,
                'empcode': employee.empcode,
                'firstname': employee.firstname,
                'middlename': employee.middlename,
                'lastname': employee.lastname,
                'gender': employee.gender,
                'employeeaddress': employee.employeeaddress,
                'date_of_joining': employee.date_of_joining.isoformat() if employee.date_of_joining else None,
                'designation': employee.designation,
                'employee_mobile': employee.employee_mobile,
                'employee_age': employee.employee_age,
                'form_id': form_data_obj.form.id,
                'form_name': form_data_obj.form.form_name,
                'form_data': form_data_obj.form_data
            }
            
            # Get form fields
            form_fields = FormField.objects.filter(form=form_data_obj.form).values(
                'id', 'field_name', 'field_type', 'is_required'
            )
            
            return JsonResponse({
                'status': 1,
                'employee': employee_data,
                'fields': list(form_fields)
            })
        except Employee.DoesNotExist:
            return JsonResponse({'status': 0, 'message': 'Employee not found.'})
        except EmployeeFormData.DoesNotExist:
            return JsonResponse({'status': 0, 'message': 'No form data found for this employee.'})


class UpdateEmployeeView(View):
    """Update employee and their form data"""
    
    def post(self, request, *args, **kwargs):
        try:
            data = json.loads(request.body)
            employee_id = data.get('employee_id')
            
            if not employee_id:
                return JsonResponse({'status': 0, 'message': 'Employee ID is required.'})
            
            employee = Employee.objects.get(id=employee_id)
            
            # Update employee basic info
            employee.firstname = data.get('employee_name', employee.firstname)
            employee.middlename = data.get('employee_middle_name', employee.middlename)
            employee.lastname = data.get('employee_last_name', employee.lastname)
            employee.gender = data.get('employee_gender', employee.gender)
            employee.employeeaddress = data.get('employee_address', employee.employeeaddress)
            employee.date_of_joining = data.get('employee_date_of_joining', employee.date_of_joining)
            employee.designation = data.get('employee_designation', employee.designation)
            employee.employee_mobile = data.get('employee_phone', employee.employee_mobile)
            employee.employee_age = data.get('employee_age', employee.employee_age)
            employee.save()
            
            # Update form data
            form_fields_data = data.get('form_fields_data', {})
            if form_fields_data:
                form_data_obj = EmployeeFormData.objects.get(employee=employee)
                form_data_obj.form_data = form_fields_data
                form_data_obj.save()
            
            return JsonResponse({'status': 1, 'message': 'Employee updated successfully.'})
        except Employee.DoesNotExist:
            return JsonResponse({'status': 0, 'message': 'Employee not found.'})
        except Exception as e:
            return JsonResponse({'status': 0, 'message': f'Error: {str(e)}'})


class DeleteEmployeeView(View):
    """Delete an employee"""
    
    def post(self, request, *args, **kwargs):
        try:
            data = json.loads(request.body)
            employee_id = data.get('employee_id')
            
            if not employee_id:
                return JsonResponse({'status': 0, 'message': 'Employee ID is required.'})
            
            employee = Employee.objects.get(id=employee_id)
            employee.delete()
            
            return JsonResponse({'status': 1, 'message': 'Employee deleted successfully.'})
        except Employee.DoesNotExist:
            return JsonResponse({'status': 0, 'message': 'Employee not found.'})
        except Exception as e:
            return JsonResponse({'status': 0, 'message': f'Error: {str(e)}'})