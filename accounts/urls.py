from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views
from django.conf.urls import url
from django.contrib.auth.decorators import login_required

app_name = 'accounts'


urlpatterns = [
    path('login/', views.LoginView.as_view(), name='login'),
    path('register/', views.RegistrationView.as_view(), name='register'),
    path('logout/', LogoutView.as_view(next_page='accounts:login'), name='logout'),

    url(r'dashboard/', login_required(views.DashboardView.as_view()), name='dashboard'),
    url(r'profile/', login_required(views.ProfileView.as_view()), name='profile'),
    url(r'change-password/', login_required(views.ChangePasswordView.as_view()), name='change-password'),
    url(r'dashboard-stats/', login_required(views.DashboardStatsView.as_view()), name='dashboard-stats'),   
    
]
