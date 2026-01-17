from django.urls import path
from . import views
from django.conf.urls import url
from django.contrib.auth.decorators import login_required

app_name = 'employees'


urlpatterns = [
    url(r'employee-view/', login_required(views.Employeeview.as_view()), name='employee-view'),
    url(r'employee-master-save/', login_required(views.SaveEmployeeMaster.as_view()), name='employee-master-save'),
    url(r'get-form-fields/', login_required(views.GetFormFieldsForEmployeeView.as_view()), name='get-form-fields'),
    url(r'employee-list/', login_required(views.GetEmployeeListView.as_view()), name='employee-list'),    url(r'employee-list-datatable/', login_required(views.GetEmployeeListDataTableView.as_view()), name='employee-list-datatable'),    url(r'employee-detail/', login_required(views.GetEmployeeDetailView.as_view()), name='employee-detail'),
    url(r'employee-update/', login_required(views.UpdateEmployeeView.as_view()), name='employee-update'),
    url(r'employee-delete/', login_required(views.DeleteEmployeeView.as_view()), name='employee-delete'),
]
