# accounts/forms.py

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile

class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        label='البريد الإلكتروني',
        help_text='مطلوب - استخدم بريد صحيح'
    )
    first_name = forms.CharField(
        max_length=100, 
        required=False,  # اختياري
        label='الاسم الأول'
    )
    last_name = forms.CharField(
        max_length=100, 
        required=False,  # اختياري
        label='اسم العائلة'
    )
    
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']
        labels = {
            'username': 'اسم المستخدم',
        }
        help_texts = {
            'username': 'مطلوب. 150 حرف أو أقل. حروف، أرقام و @/./+/-/_ فقط.',
        }

class UserUpdateForm(forms.ModelForm):
    email = forms.EmailField()
    
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['phone_number', 'birth_date', 'city', 'school', 'grade']
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
        }