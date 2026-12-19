from .models import BusinessSettings


def get_business_settings():

    settings, created = (

        BusinessSettings.objects.get_or_create(

            pk=1,

        )

    )

    return settings