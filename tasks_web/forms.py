from django import forms
from tasks.models import User, Task

class UserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'role', 'manager']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['manager'].queryset = User.objects.filter(role=User.ROLE_ADMIN)

    def save(self, commit=True):
        user = super().save(commit=False)
        if self.cleaned_data['role'] != User.ROLE_USER:
            user.manager = None
        if self.cleaned_data['password']:
            user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'assigned_to', 'due_date', 'status', 'completion_report', 'worked_hours']
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if user.role == User.ROLE_SUPERADMIN:
            self.fields['assigned_to'].queryset = User.objects.filter(role=User.ROLE_USER)
        else:
            self.fields['assigned_to'].queryset = user.managed_users.filter(role=User.ROLE_USER)