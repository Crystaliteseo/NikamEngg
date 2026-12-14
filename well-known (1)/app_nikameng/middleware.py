from django.http import HttpResponsePermanentRedirect


class WwwToNonWwwRedirectMiddleware:
    """
    Send www.nikamengineering.com visitors to nikamengineering.com
    with a 301 redirect, so Google only sees one copy of the site.

    The same rule is also in .htaccess. This is a backup in case the
    server skips the .htaccess rule.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        host = request.META.get('HTTP_HOST', '').lower()

        if host.startswith('www.'):
            new_url = 'https://' + host[4:] + request.get_full_path()
            return HttpResponsePermanentRedirect(new_url)

        return self.get_response(request)
