from .business import BUSINESS


def business_details(request):
    return {
        "business": BUSINESS,
    }