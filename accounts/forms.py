from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError


class LoginForm(forms.Form):
    """Custom login form with proper validation"""
    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter username',
            'autocomplete': 'username'
        })
    )
    password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter password',
            'autocomplete': 'current-password'
        })
    )

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get('username', '').strip().upper()
        password = cleaned_data.get('password')

        if not username:
            raise ValidationError("Username is required.")
        
        if not password:
            raise ValidationError("Password is required.")

        # Check if user exists
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            raise ValidationError("Invalid username or password.")

        # Verify password
        if not user.check_password(password):
            raise ValidationError("Invalid username or password.")

        # Check if user is active
        if not user.is_active:
            raise ValidationError("This account is inactive.")

        cleaned_data['user'] = user
        return cleaned_data


class CustomAuthenticationForm(AuthenticationForm):
    """Extended Django AuthenticationForm with custom styling"""
    username = forms.CharField(
        max_length=254,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username',
            'autocomplete': 'username',
            'autofocus': True
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password',
            'autocomplete': 'current-password'
        })
    )

    def clean(self):
        username = self.cleaned_data.get('username')
        password = self.cleaned_data.get('password')

        if username and password:
            self.user_cache = None
            try:
                user = User.objects.get(username=username.strip().upper())
            except User.DoesNotExist:
                raise ValidationError("Invalid username or password.")

            if not user.check_password(password):
                raise ValidationError("Invalid username or password.")

            if not user.is_active:
                raise ValidationError("This account is inactive.")

            self.user_cache = user

        return self.cleaned_data

    def get_user(self):
        return self.user_cache
