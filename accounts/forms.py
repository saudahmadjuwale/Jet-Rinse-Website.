from django import forms
from django.contrib.auth.forms import AuthenticationForm


class OwnerLoginForm(AuthenticationForm):

    username = forms.CharField(
        label="Username",
        max_length=150,
        widget=forms.TextInput(
            attrs={
                "class": "auth-input",
                "placeholder": "Enter your username",
                "autocomplete": "username",
                "autofocus": True,
            }
        ),
    )

    password = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                "class": "auth-input",
                "placeholder": "Enter your password",
                "autocomplete": "current-password",
            }
        ),
    )

    remember_me = forms.BooleanField(
        required=False,
        label="Remember me",
    )

    def confirm_login_allowed(self, user):

        super().confirm_login_allowed(user)

        if not user.is_superuser:

            raise forms.ValidationError(
                "Invalid username or password.",
                code="invalid_login",
            )