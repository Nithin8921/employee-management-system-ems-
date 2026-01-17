from django.shortcuts import render
from django.views.generic import TemplateView, View
from .models import Forms, FormField
from django.http import HttpResponse, JsonResponse, FileResponse
import json

# Create your views here.


class Formview(TemplateView):
    template_name = 'forms.html'

    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['forms']=Forms.objects.all()
        return context
    
class SaveFormMaster(View):

    def post(self, request, *args, **kwargs):
        # import pdb; pdb.set_trace()
        form_name = request.POST.get('name')   
        form_description = request.POST.get('description') 
        if form_name:
            form_instance = Forms.objects.create(
                form_name=form_name,
                form_description=form_description
            )
            form_instance.save()
            return JsonResponse({'status': 1,'message': 'Form created successfully.', 'form_id': form_instance.id})
        else:
            return JsonResponse({'status': 0,'message': 'Form name is required.'})
        
class FormlistView(View):

    def get(self, request, *args, **kwargs):
        forms = Forms.objects.all().values('id', 'form_name', 'form_description', 'created_at', 'updated_at')
        forms_list = list(forms)
        return JsonResponse({'forms': forms_list})


class GetFormFieldsView(View):
    """Get all fields for a selected form"""
    
    def get(self, request, *args, **kwargs):
        form_id = request.GET.get('form_id')
        
        if not form_id:
            return JsonResponse({'status': 0, 'message': 'Form ID is required.'})
        
        try:
            form = Forms.objects.get(id=form_id)
            fields = FormField.objects.filter(form_id=form_id).values(
                'id', 'field_name', 'field_type', 'is_required', 'created_at', 'updated_at'
            )
            return JsonResponse({
                'status': 1,
                'form': {'id': form.id, 'name': form.form_name, 'description': form.form_description},
                'fields': list(fields)
            })
        except Forms.DoesNotExist:
            return JsonResponse({'status': 0, 'message': 'Form not found.'})


class SaveFormFieldView(View):
    """Add or update a form field"""
    
    def post(self, request, *args, **kwargs):
        try:
            data = json.loads(request.body)
            form_id = data.get('form_id')
            field_id = data.get('field_id')
            field_name = data.get('field_name')
            field_type = data.get('field_type')
            is_required = data.get('is_required', False)
            
            if not all([form_id, field_name, field_type]):
                return JsonResponse({'status': 0, 'message': 'Form ID, field name, and field type are required.'})
            
            form = Forms.objects.get(id=form_id)
            
            if field_id:
                # Update existing field
                field = FormField.objects.get(id=field_id, form_id=form_id)
                field.field_name = field_name
                field.field_type = field_type
                field.is_required = is_required
                field.save()
                message = 'Field updated successfully.'
            else:
                # Create new field
                field = FormField.objects.create(
                    form=form,
                    field_name=field_name,
                    field_type=field_type,
                    is_required=is_required
                )
                message = 'Field added successfully.'
            
            return JsonResponse({
                'status': 1,
                'message': message,
                'field': {
                    'id': field.id,
                    'field_name': field.field_name,
                    'field_type': field.field_type,
                    'is_required': field.is_required,
                    'created_at': field.created_at.isoformat(),
                    'updated_at': field.updated_at.isoformat()
                }
            })
        except Forms.DoesNotExist:
            return JsonResponse({'status': 0, 'message': 'Form not found.'})
        except FormField.DoesNotExist:
            return JsonResponse({'status': 0, 'message': 'Field not found.'})
        except json.JSONDecodeError:
            return JsonResponse({'status': 0, 'message': 'Invalid JSON.'})
        except Exception as e:
            return JsonResponse({'status': 0, 'message': f'Error: {str(e)}'})


class DeleteFormFieldView(View):
    """Delete a form field"""
    
    def post(self, request, *args, **kwargs):
        try:
            data = json.loads(request.body)
            field_id = data.get('field_id')
            form_id = data.get('form_id')
            
            if not all([field_id, form_id]):
                return JsonResponse({'status': 0, 'message': 'Field ID and Form ID are required.'})
            
            field = FormField.objects.get(id=field_id, form_id=form_id)
            field.delete()
            
            return JsonResponse({'status': 1, 'message': 'Field deleted successfully.'})
        except FormField.DoesNotExist:
            return JsonResponse({'status': 0, 'message': 'Field not found.'})
        except json.JSONDecodeError:
            return JsonResponse({'status': 0, 'message': 'Invalid JSON.'})
        except Exception as e:
            return JsonResponse({'status': 0, 'message': f'Error: {str(e)}'})