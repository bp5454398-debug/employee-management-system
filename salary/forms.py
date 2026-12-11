"""Salary forms."""
from django import forms
from .models import SalaryRecord


MONTH_CHOICES = [
    (1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'),
    (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'),
    (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December'),
]


class SalaryRecordForm(forms.ModelForm):
    month = forms.ChoiceField(choices=MONTH_CHOICES, widget=forms.Select(attrs={'class': 'form-select'}))

    class Meta:
        model = SalaryRecord
        fields = ['employee', 'month', 'year', 'basic_salary', 'bonus', 'deductions',
                  'payment_date', 'payment_status', 'notes']
        widgets = {
            'employee': forms.Select(attrs={'class': 'form-select'}),
            'year': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Year'}),
            'basic_salary': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Basic Salary'}),
            'bonus': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Bonus'}),
            'deductions': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Deductions'}),
            'payment_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'payment_status': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }
