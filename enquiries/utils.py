from .models import Enquiry


def get_initial_service(request):

    selected_service = request.GET.get(
        "service",
        ""
    )

    valid_services = {
        value
        for value, label in Enquiry.Service.choices
    }

    if selected_service in valid_services:
        return selected_service

    return ""