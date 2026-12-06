from django import forms

from .models import Teacher


class TeacherForm(forms.ModelForm):
    class Meta:
        model = Teacher
        fields = ["first_name", "last_name", "email", "subject"]

    def clean_email(self):
        email = self.cleaned_data["email"]
        if not email.lower().endswith("@isepat.edu.sn"):
            raise forms.ValidationError(
                "L'adresse doit utiliser le domaine @isepat.edu.sn."
            )
        return email
