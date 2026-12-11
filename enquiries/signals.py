import logging

from django.db import transaction
from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import EnquiryPhoto


logger = logging.getLogger(__name__)


@receiver(post_delete, sender=EnquiryPhoto)
def delete_enquiry_photo_file(
    sender,
    instance,
    using,
    **kwargs
):

    if not instance.image:

        return

    storage = instance.image.storage

    filename = instance.image.name


    def delete_file():

        try:

            storage.delete(filename)

        except OSError:

            logger.exception(
                "Failed to delete a private enquiry photo."
            )


    transaction.on_commit(
        delete_file,
        using=using
    )