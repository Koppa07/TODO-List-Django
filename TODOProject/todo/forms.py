from django import forms

from .models import Todo, User


class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['name', 'email', 'password']
        widgets = {'password': forms.PasswordInput()}


class TodoForm(forms.ModelForm):
    class Meta:
        model = Todo
        fields = ['title', 'description']
