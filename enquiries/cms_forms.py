from django import forms

from .models import Enquiry


# ==================================================
# ENQUIRY MANAGEMENT FORM
# ==================================================

class EnquiryManagementForm(forms.ModelForm):

    expected_updated_at = forms.CharField(
        widget=forms.HiddenInput()
    )

    internal_notes = forms.CharField(
        required=False,
        max_length=5000,
        widget=forms.Textarea(
            attrs={
                "class": "enq-input",
                "rows": 6,
                "placeholder": (
                    "Record internal information, "
                    "customer requirements and reminders..."
                ),
            }
        ),
    )
    follow_up_date = forms.DateField(

        required=False,

        label="Next follow-up date",

        input_formats=["%Y-%m-%d"],

        widget=forms.DateInput(

            format="%Y-%m-%d",

            attrs={

                "type": "date",

                "class": "enq-input",

            },

        ),

        help_text=(
            "Select the next date to contact this customer. "
            "Leave empty to remove the scheduled follow-up."
        ),

    )

    class Meta:

        model = Enquiry

        fields = [

            "status",

            "quoted_price",

            "follow_up_date",

            "internal_notes",

        ]

        labels = {

            "status": "Enquiry status",

            "quoted_price": "Quotation amount (£)",

        }

        widgets = {

            "status": forms.Select(
                attrs={
                    "class": "enq-input",
                }
            ),

            "quoted_price": forms.NumberInput(
                attrs={
                    "class": "enq-input",
                    "min": "0",
                    "step": "0.01",
                    "placeholder": "0.00",
                }
            ),

        }


    def clean(self):

        cleaned_data = super().clean()

        status = cleaned_data.get("status")

        quoted_price = cleaned_data.get(
            "quoted_price"
        )

        if status in {

            Enquiry.Status.QUOTED,

            Enquiry.Status.BOOKED,

            Enquiry.Status.COMPLETED,

        }:

            if quoted_price is None:

                self.add_error(

                    "quoted_price",

                    "Enter a quotation amount before "
                    "selecting this status."

                )

        return cleaned_data


# ==================================================
# ADD ACTIVITY NOTE
# ==================================================

class EnquiryNoteForm(forms.Form):

    note = forms.CharField(

        label="Activity note",

        max_length=2000,

        widget=forms.Textarea(
            attrs={
                "class": "enq-input",
                "rows": 4,
                "placeholder": (
                    "Record a customer conversation, "
                    "follow-up or important update..."
                ),
            }
        ),

    )


# ==================================================
# FILTER FORM
# ==================================================

class EnquiryFilterForm(forms.Form):

    SORT_CHOICES = [

        ("newest", "Newest first"),

        ("oldest", "Oldest first"),

        ("updated", "Recently updated"),

        ("quote_high", "Highest quotation"),

        ("quote_low", "Lowest quotation"),

        ("customer", "Customer name"),

    ]


    q = forms.CharField(
        required=False,
        max_length=150,
        label="Search enquiries",
        widget=forms.TextInput(
            attrs={
                "class": "enq-input",
                "placeholder": (
                    "Name, phone, email or reference..."
                ),
            }
        ),
    )

    status = forms.ChoiceField(
        required=False,
        choices=[
            ("", "All statuses"),
            *Enquiry.Status.choices,
        ],
        widget=forms.Select(
            attrs={"class": "enq-input"}
        ),
    )

    service = forms.ChoiceField(
        required=False,
        choices=[
            ("", "All services"),
            *Enquiry.Service.choices,
        ],
        widget=forms.Select(
            attrs={"class": "enq-input"}
        ),
    )

    date_from = forms.DateField(
        required=False,
        label="Received from",
        widget=forms.DateInput(
            attrs={
                "class": "enq-input",
                "type": "date",
            }
        ),
    )

    date_to = forms.DateField(
        required=False,
        label="Received to",
        widget=forms.DateInput(
            attrs={
                "class": "enq-input",
                "type": "date",
            }
        ),
    )

    sort = forms.ChoiceField(
        required=False,
        choices=SORT_CHOICES,
        initial="newest",
        widget=forms.Select(
            attrs={"class": "enq-input"}
        ),
    )


    def clean(self):

        cleaned_data = super().clean()

        date_from = cleaned_data.get(
            "date_from"
        )

        date_to = cleaned_data.get(
            "date_to"
        )

        if (
            date_from
            and date_to
            and date_from > date_to
        ):

            self.add_error(

                "date_to",

                "The end date cannot be before "
                "the start date."

            )

        return cleaned_data


# ==================================================
# DELETE CONFIRMATION
# ==================================================

class EnquiryDeleteForm(forms.Form):

    reference = forms.CharField(
        max_length=24,
        label="Confirm enquiry reference",
        widget=forms.TextInput(
            attrs={
                "class": "enq-input",
                "autocomplete": "off",
            }
        ),
    )

    confirm = forms.BooleanField(

        label=(
            "I confirm that this enquiry can be "
            "permanently deleted under our "
            "data retention obligations."
        ),

        required=True,

    )


    def __init__(self, *args, enquiry, **kwargs):

        super().__init__(*args, **kwargs)

        self.enquiry = enquiry


    def clean_reference(self):

        reference = self.cleaned_data[
            "reference"
        ].strip()

        if reference != self.enquiry.reference:

            raise forms.ValidationError(

                "The enquiry reference does not match."

            )

        return reference