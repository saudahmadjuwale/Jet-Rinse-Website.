from django import forms

from .models import PortfolioPost


class PortfolioPostForm(forms.ModelForm):

    class Meta:

        model = PortfolioPost

        fields = [
            "title",
            "category",
            "caption",
            "permission_confirmed",
        ]

        widgets = {

            "title": forms.TextInput(
                attrs={
                    "class": "cms-input",
                    "placeholder": "e.g. Driveway restoration",
                }
            ),

            "category": forms.Select(
                attrs={
                    "class": "cms-input",
                }
            ),

            "caption": forms.Textarea(
                attrs={
                    "class": "cms-input",
                    "rows": 6,
                    "placeholder": (
                        "Describe the completed work..."
                    ),
                }
            ),

        }

        labels = {
            "title": "Project title",
            "category": "Service category",
            "caption": "Caption",
            "permission_confirmed": (
                "I confirm that we have permission "
                "to publish these photographs and videos."
            ),
        }