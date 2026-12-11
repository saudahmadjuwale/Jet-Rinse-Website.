
from django.http import HttpResponseForbidden


class PreviewMiddleware:

    def __init__(self, get_response):

        self.get_response = get_response


    def __call__(self, request):

        path = request.path_info


        # Disable administrative access on preview.

        if path.startswith(("/admin/", "/cms/")):

            response = HttpResponseForbidden(
                "Administration is unavailable "
                "on this development preview."
            )


        # Prevent real customer submissions.

        elif request.method not in (
            "GET", "HEAD", "OPTIONS"
        ):

            response = HttpResponseForbidden(
                "This is a development preview. "
                "Form submissions are currently disabled."
            )


        else:

            response = self.get_response(request)


        # Discourage search engine indexing.

        response["X-Robots-Tag"] = (
            "noindex, nofollow, noarchive"
        )

        return response
