import datetime
from django.shortcuts import render, redirect
from django.views.generic import TemplateView, View
from django.contrib.auth import authenticate, logout, login
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseRedirect, JsonResponse
from django.urls import reverse, reverse_lazy
from django.utils.translation import gettext as _


from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import (
    UserRegistrationSerializer,
    UserLoginSerializer,
    UserSerializer,
    ChangePasswordSerializer,
)

from employees.models import Employee
from forms.models import Forms
class LoginView(TemplateView):
    template_name = 'login.html'

    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return HttpResponseRedirect(reverse('accounts:dashboard'))
        return super().get(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        # import pdb;pdb.set_trace()
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        if not username:
            messages.error(request, "Username is required.")
            return render(request, self.template_name)

        if not password:
            messages.error(request, "Password is required.")
            return render(request, self.template_name)

        if not User.objects.filter(username=username).exists():
            messages.error(request, "User does not exist.")
            return render(request, self.template_name)
        else:
            user_obj = User.objects.get(username=username)
            if not user_obj.is_active:
                messages.error(request, "This account is inactive.")
                return render(request, self.template_name)
            else:
                user = authenticate(request, username=username, password=password)
                if user is None:
                    messages.error(request, "Invalid username or password.")
                    return render(request, self.template_name)
                else:
                    login(request, user)
                    return HttpResponseRedirect(reverse('accounts:dashboard'))
                        

class RegistrationView(TemplateView):
    template_name = 'register.html'

    def get(self, request, *args, **kwargs):
        if self.request.user.is_authenticated:
            return HttpResponseRedirect(reverse('accounts:dashboard'))

        return super().get(request, *args, **kwargs)

    def post(self, request):
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')

        if not all([username, email, password, password_confirm]):
            messages.error(request, "All fields are required.")
            return render(request, self.template_name)

        if password != password_confirm:
            messages.error(request, "Passwords do not match.")
            return render(request, self.template_name)

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, self.template_name)

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return render(request, self.template_name)

        try:
            user = User.objects.create_user(username=username, email=email, password=password)
            login(request, user)
            messages.success(request, "Registration successful!")
            return HttpResponseRedirect(reverse('accounts:dashboard'))
        except Exception as e:
            messages.error(request, f"Registration failed: {str(e)}")
            return render(request, self.template_name)


class DashboardView(TemplateView):
    template_name = 'dashboard.html'

    def get(self, request, *args, **kwargs):
        if not self.request.user.is_authenticated:
            return HttpResponseRedirect(reverse('accounts:login'))

        return super().get(request, *args, **kwargs)
    



User = get_user_model()


class UserRegistrationView(viewsets.ViewSet):
    """User registration endpoint"""
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def register(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                'message': 'User registered successfully',
                'user': UserSerializer(user).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserLoginView(TokenObtainPairView):
    """User login endpoint with JWT tokens"""
    serializer_class = UserLoginSerializer
    permission_classes = [AllowAny]


class UserProfileViewSet(viewsets.ViewSet):
    """User profile endpoints"""
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current user profile"""
        serializer = UserSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['put'])
    def update_profile(self, request):
        """Update current user profile"""
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Profile updated successfully',
                'user': serializer.data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def change_password(self, request):
        """Change user password"""
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Password changed successfully'
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ProfileView(TemplateView):
    template_name = 'profile.html'

    def get(self, request, *args, **kwargs):
        if not self.request.user.is_authenticated:
            return HttpResponseRedirect(reverse('accounts:login'))

        return super().get(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.request.user
        return context
    
class LogoutView(View):
    """User logout view"""
    
    def get(self, request):
        logout(request)
        return HttpResponseRedirect(reverse('accounts:login'))
    
class DashboardStatsView(View):
    """View to fetch dashboard data like total users, total employees, total forms"""
    
    def get(self, request):
        if not request.user.is_authenticated:
            return JsonResponse({'status': 0, 'message': 'Unauthorized'}, status=401)
        
        total_users = User.objects.count()
        # Assuming Employee and Form models exist

        total_employees = Employee.objects.count()
        total_forms = Forms.objects.count()
        
        data = {
            'total_users': total_users,
            'total_employees': total_employees,
            'total_forms': total_forms,
            'created_today': Employee.objects.filter(date_of_joining=datetime.date.today()).count(),
            'created_week': Employee.objects.filter(date_of_joining__gte=datetime.date.today()-datetime.timedelta(days=7)).count(),
            'created_month': Employee.objects.filter(date_of_joining__gte=datetime.date.today()-datetime.timedelta(days=30)).count()
        }
        
        return JsonResponse({'status': 1, 'data': data})    
    
class ChangePasswordView(View):
   
   def post(self, request, *args, **kwargs):
       if not request.user.is_authenticated:
           return JsonResponse({'status': 0, 'message': 'Unauthorized'}, status=401)
       
       old_password = request.POST.get('old_password')
       new_password = request.POST.get('new_password')
       new_password2 = request.POST.get('new_password2')
       
       if not all([old_password, new_password, new_password2]):
           return JsonResponse({'status': 0, 'message': 'All fields are required.'})
       
       if new_password != new_password2:
           return JsonResponse({'status': 0, 'message': 'New passwords do not match.'})
       
       user = request.user
       
       if not user.check_password(old_password):
           return JsonResponse({'status': 0, 'message': 'Old password is incorrect.'})
       
       user.set_password(new_password)
       user.save()
       
       return JsonResponse({'status': 1, 'message': 'Password changed successfully.'})