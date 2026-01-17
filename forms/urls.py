from django.urls import path
from . import views
from django.conf.urls import url
from django.contrib.auth.decorators import login_required

app_name = 'forms'


urlpatterns = [
    url(r'form-view/', login_required(views.Formview.as_view()), name='form-view'),
    url(r'form-master-listing/', login_required(views.FormlistView.as_view()), name='form-master-listing'),
    url(r'form-master-save/', login_required(views.SaveFormMaster.as_view()), name='form-master-save'),
    url(r'get-form-fields/', login_required(views.GetFormFieldsView.as_view()), name='get-form-fields'),
    url(r'save-form-field/', login_required(views.SaveFormFieldView.as_view()), name='save-form-field'),
    url(r'delete-form-field/', login_required(views.DeleteFormFieldView.as_view()), name='delete-form-field'),
]
