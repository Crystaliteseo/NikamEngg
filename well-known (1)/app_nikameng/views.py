import os
import json
import logging
import re
import urllib.parse
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

from django.conf import settings
from django.shortcuts import render, redirect
from django.core.paginator import Paginator
from django.core.mail import EmailMessage
from django.http import Http404, HttpResponse, JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages

logger = logging.getLogger(__name__)
# ==========================================================
# HOME
# ==========================================================

def home(request):

    cards = [
        {
            'icon': 'images/Machine-Develope.webp',
            'label': 'Machine Design as per FSSAI Norms'
        },
        {
            'icon': 'images/FOOD-GRADE.webp',
            'label': 'Food Grade'
        },
        {
            'icon': 'images/Every-Time-Expects.webp',
            'label': 'Every Time Expects From Oil Machine For Oil'
        },
        {
            'icon': 'images/Machine-Maintenance.webp',
            'label': 'Maintenance Machine'
        },
    ]

    return render(
        request,
        'home.html',
        {'cards': cards}
    )


# ==========================================================
# ABOUT
# ==========================================================

def about(request):
    return render(request, 'about.html')


# ==========================================================
# HISTORY
# ==========================================================

def history(request):
    return render(request, 'history.html')


# ==========================================================
# OBJECTIVE
# ==========================================================

def objective(request):
    return render(request, 'objective.html')


# ==========================================================
# INFRASTRUCTURE
# ==========================================================

def infrastructure(request):
    return render(request, 'infrastructure.html')


# ==========================================================
# WHY CHOOSE US
# ==========================================================

def whychooseus(request):
    return render(request, 'whychooseus.html')


# ==========================================================
# DIRECTORS
# ==========================================================

def directors(request):
    return render(request, 'directors.html')


# ==========================================================
# CHAT WITH US
# ==========================================================

def chat_with_us(request):
    return render(request, 'chat-with-us.html')


# ==========================================================
# OIL GHANI MACHINE
# ==========================================================

def oilghanimachine(request):

    oil_data = [
        {
            "seed": "GROUNDNUT OIL",
            "oil": "46-50% (Depends on oil seed quality)"
        },
        {
            "seed": "SESAME OIL",
            "oil": "46-50% (Depends on oil seed quality)"
        },
        {
            "seed": "COCONUT OIL",
            "oil": "65-68% (Depends on oil seed quality)"
        },
        {
            "seed": "ALMOND OIL",
            "oil": "48-50% (Depends on oil seed quality)"
        },
        {
            "seed": "WALNUT OIL",
            "oil": "65-68% (Depends on oil seed quality)"
        },
        {
            "seed": "CASHEW OIL",
            "oil": "45-55% (Depends on oil seed quality)"
        },
        {
            "seed": "SAFFLOWER OIL",
            "oil": "40-48% (Depends on oil seed quality)"
        },
        {
            "seed": "SUNFLOWER OIL",
            "oil": "35-40% (Depends on oil seed quality)"
        },
        {
            "seed": "MUSTARD OIL",
            "oil": "28-35% (Depends on oil seed quality)"
        },
        {
            "seed": "FLAXSEED OIL",
            "oil": "28-35% (Depends on oil seed quality)"
        },
    ]

    search_query = request.GET.get('search', '').strip().lower()

    try:
        entries = int(request.GET.get('entries', 10))

        if entries <= 0:
            entries = 10

    except (ValueError, TypeError):
        entries = 10

    page_number = request.GET.get('page', 1)

    if search_query:
        oil_data = [
            item
            for item in oil_data
            if search_query in item['seed'].lower()
        ]

    paginator = Paginator(oil_data, entries)
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'entries': entries,
        'search': request.GET.get('search', ''),
    }

    return render(
        request,
        'oilghanimachine.html',
        context
    )


# ==========================================================
# GALLERY
# ==========================================================

def gallery(request):

    gallery_path = os.path.join(
        str(settings.BASE_DIR),
        'static',
        'gallery'
    )

    images = []

    if os.path.exists(gallery_path):

        try:
            files = os.listdir(gallery_path)
        except OSError:
            files = []

        for filename in files:

            if filename.lower().endswith(
                ('.png', '.jpg', '.jpeg', '.webp')
            ):
                images.append(
                    'gallery/' + filename
                )

    images.sort()

    return render(
        request,
        'gallery.html',
        {
            'images': images
        }
    )


# ==========================================================
# YOUTUBE
# ==========================================================

def youtube(request):
    return render(request, 'youtube.html')


# ==========================================================
# CERTIFICATION
# ==========================================================

def certification(request):
    return render(request, 'certification.html')


# ==========================================================
# BLOG
# ==========================================================

# These posts are 301-redirected in .htaccess to the main price page,
# so the blog list should not link to them.
REDIRECTED_BLOG_SLUGS = {
    'wooden-ghani-machine-price',
    'ghani-machine-price-guide-nikam-engineering',
}


def _load_published_blogs():
    """Read data/blog.json and return published posts, newest first."""

    json_file = Path(settings.BASE_DIR) / 'data' / 'blog.json'

    try:
        with open(str(json_file), 'r', encoding='utf-8') as file:
            data = json.load(file)
    except (IOError, ValueError):
        logger.exception('Could not read blog.json for the blog list.')
        return []

    posts = []

    for item in data.get('blogs', []):

        if not isinstance(item, dict):
            continue

        slug = str(item.get('slug', '')).strip()

        if (
            not slug
            or item.get('status') != 'publish'
            or slug.lower() in REDIRECTED_BLOG_SLUGS
        ):
            continue

        excerpt = str(item.get('excerpt', '')).strip()

        if len(excerpt) > 150:
            excerpt = excerpt[:150].rsplit(' ', 1)[0] + '...'

        posts.append({
            'title': item.get('title', ''),
            'url': '/' + slug + '/',
            'excerpt': excerpt,
            'date': str(item.get('date', '')),
        })

    # ISO dates sort correctly as text
    posts.sort(key=lambda post: post['date'], reverse=True)

    return posts


# ==========================================================
# SITEMAP  (https://nikamengineering.com/sitemap.xml)
# ==========================================================
# Built fresh from the page list below + data/blog.json, so a
# new blog post shows up in the sitemap by itself.
# When you change a page, update its date here.
# When you change a blog post, update its "modified" date in blog.json.

SITE_URL = 'https://nikamengineering.com'

SITEMAP_PAGES = [
    # (address, last changed)
    ('/', '2026-12-14'),
    ('/oil-ghani-machine/', '2026-12-14'),
    ('/about-us-oil-extraction-machine/', '2026-12-14'),
    ('/history-wooden-oil-ghani-machine/', '2026-12-14'),
    ('/objective/', '2026-12-14'),
    ('/infrastructure/', '2026-12-14'),
    ('/why-choose-us/', '2026-12-14'),
    ('/directors/', '2026-12-14'),
    ('/certification/', '2026-12-14'),
    ('/gallery/', '2026-12-14'),
    ('/youtube/', '2026-12-14'),
    ('/blog/', None),  # uses the newest blog post date
    ('/contact/', '2026-12-14'),
]


def _sitemap_blog_entries():
    """Published blog posts that are not redirected: (url, lastmod)."""

    json_file = Path(settings.BASE_DIR) / 'data' / 'blog.json'

    try:
        with open(str(json_file), 'r', encoding='utf-8') as file:
            data = json.load(file)
    except (IOError, ValueError):
        logger.exception('Could not read blog.json for the sitemap.')
        return []

    entries = []

    for item in data.get('blogs', []):

        if not isinstance(item, dict):
            continue

        slug = str(item.get('slug', '')).strip().lower()
        seo = item.get('seo') if isinstance(item.get('seo'), dict) else {}

        if (
            not slug
            or item.get('status') != 'publish'
            or slug in REDIRECTED_BLOG_SLUGS
            or 'noindex' in str(seo.get('robots', '')).lower()
        ):
            continue

        # "2026-12-14T00:00:00+05:30" -> "2026-12-14"
        lastmod = str(item.get('modified') or item.get('date') or '')[:10]

        entries.append(('/' + slug + '/', lastmod))

    # Newest first
    entries.sort(key=lambda entry: entry[1], reverse=True)

    return entries


def sitemap_xml(request):

    blog_entries = _sitemap_blog_entries()
    newest_blog_date = max(
        [lastmod for _, lastmod in blog_entries if lastmod] or ['']
    )

    entries = []

    for path_url, lastmod in SITEMAP_PAGES:
        if path_url == '/blog/':
            lastmod = newest_blog_date
        entries.append((path_url, lastmod))

    entries.extend(blog_entries)

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]

    seen = set()

    for path_url, lastmod in entries:

        if path_url in seen:
            continue
        seen.add(path_url)

        lines.append('  <url>')
        lines.append('    <loc>{}</loc>'.format(escape(SITE_URL + path_url)))
        if lastmod:
            lines.append('    <lastmod>{}</lastmod>'.format(escape(lastmod)))
        lines.append('  </url>')

    lines.append('</urlset>')

    return HttpResponse(
        '\n'.join(lines) + '\n',
        content_type='application/xml; charset=utf-8'
    )


def blog(request):
    return render(
        request,
        'blog.html',
        {'posts': _load_published_blogs()}
    )


# ==========================================================
# CONTACT
# ==========================================================

def contact(request):

    # ------------------------------------------------------
    # GET
    # ------------------------------------------------------

    if request.method == 'GET':

        return render(
            request,
            'contact.html'
        )

    # ------------------------------------------------------
    # ONLY POST IS ALLOWED FOR FORM SUBMISSION
    # ------------------------------------------------------

    if request.method != 'POST':

        return JsonResponse(
            {
                'status': 'error',
                'message': 'Method not allowed.'
            },
            status=405
        )

    # ------------------------------------------------------
    # FORM DATA
    # ------------------------------------------------------

    first_name = request.POST.get(
        'first_name',
        ''
    ).strip()

    last_name = request.POST.get(
        'last_name',
        ''
    ).strip()

    email = request.POST.get(
        'email',
        ''
    ).strip()

    phone = request.POST.get(
        'phone',
        ''
    ).strip()

    message = request.POST.get(
        'message',
        ''
    ).strip()

    website = request.POST.get(
        'website',
        ''
    ).strip()

    # ------------------------------------------------------
    # HONEYPOT
    # ------------------------------------------------------

    if website:

        messages.error(
            request,
            'Unable to submit this form.'
        )

        return redirect('contact')

    # ------------------------------------------------------
    # VALIDATION
    # ------------------------------------------------------

    if not first_name:

        messages.error(
            request,
            'Please enter your first name.'
        )

        return redirect('contact')

    if len(first_name) > 50:

        messages.error(
            request,
            'First name is too long.'
        )

        return redirect('contact')

    if not last_name:

        messages.error(
            request,
            'Please enter your last name.'
        )

        return redirect('contact')

    if len(last_name) > 50:

        messages.error(
            request,
            'Last name is too long.'
        )

        return redirect('contact')

    if not email:

        messages.error(
            request,
            'Please enter your email address.'
        )

        return redirect('contact')

    if len(email) > 254:

        messages.error(
            request,
            'Email address is too long.'
        )

        return redirect('contact')

    if not phone:

        messages.error(
            request,
            'Please enter your phone number.'
        )

        return redirect('contact')

    if (
        not phone.isdigit()
        or len(phone) != 10
        or phone[0] not in '6789'
    ):

        messages.error(
            request,
            'Please enter a valid 10-digit mobile number.'
        )

        return redirect('contact')

    if not message:

        messages.error(
            request,
            'Please enter your message.'
        )

        return redirect('contact')

    if len(message) < 10:

        messages.error(
            request,
            'Please enter at least 10 characters in your message.'
        )

        return redirect('contact')

    if len(message) > 3000:

        messages.error(
            request,
            'Message cannot exceed 3000 characters.'
        )

        return redirect('contact')

    # ------------------------------------------------------
    # EMAIL CONFIGURATION
    # ------------------------------------------------------

    default_from_email = getattr(
        settings,
        'DEFAULT_FROM_EMAIL',
        ''
    )

    contact_emails = getattr(
        settings,
        'CONTACT_EMAILS',
        []
    )

    if not default_from_email:

        print(
            'CONTACT ERROR: DEFAULT_FROM_EMAIL is missing.'
        )

        messages.error(
            request,
            'Contact service is temporarily unavailable.'
        )

        return redirect('contact')

    if not contact_emails:

        print(
            'CONTACT ERROR: CONTACT_EMAILS is missing.'
        )

        messages.error(
            request,
            'Contact service is temporarily unavailable.'
        )

        return redirect('contact')

    # ------------------------------------------------------
    # NORMALIZE RECIPIENT
    # ------------------------------------------------------

    if isinstance(
        contact_emails,
        str
    ):

        contact_emails = [
            contact_emails
        ]

    # ------------------------------------------------------
    # FULL NAME
    # ------------------------------------------------------

    full_name = first_name + ' ' + last_name

    # ------------------------------------------------------
    # EMAIL SUBJECT
    # ------------------------------------------------------

    subject = (
        'Nikam New Contact Enquiry - '
        + full_name
    )

    # ------------------------------------------------------
    # EMAIL BODY
    # ------------------------------------------------------

    email_body = """
Nikam Engineering
New Contact Enquiry
========================================

Name:
{}


Phone Number:
{}


Email Address:
{}


Message:
{}


========================================
Sent from Nikam Engineering website.
""".format(
        full_name,
        phone,
        email,
        message
    )

    # ------------------------------------------------------
    # LOG
    # ------------------------------------------------------

    print(
        '========================================'
    )

    print(
        'CONTACT FORM SUBMITTED'
    )

    print(
        'Name:',
        full_name
    )

    print(
        'Phone:',
        phone
    )

    print(
        'Email:',
        email
    )

    print(
        '========================================'
    )

    # ------------------------------------------------------
    # SEND EMAIL
    # ------------------------------------------------------

    try:

        email_message = EmailMessage(
            subject=subject,
            body=email_body,
            from_email=default_from_email,
            to=contact_emails,
            reply_to=[email]
        )

        email_message.send(
            fail_silently=False
        )

        print(
            'CONTACT EMAIL SENT SUCCESSFULLY'
        )

        messages.success(
            request,
            'Your message has been sent successfully. '
            "We'll get back to you soon."
        )

    except Exception as error:

        print(
            '========================================'
        )

        print(
            'CONTACT EMAIL ERROR:',
            repr(error)
        )

        print(
            '========================================'
        )

        messages.error(
            request,
            'Sorry, something went wrong while '
            'sending your message. Please try again later.'
        )

    return redirect('contact')


# ==========================================================
# BLOG API
# ==========================================================

def blogs_api(request):

    json_file = (
        Path(settings.BASE_DIR)
        / 'data'
        / 'blog.json'
    )

    if not json_file.exists():

        return JsonResponse(
            {
                'blogs': []
            },
            status=404
        )

    try:

        with open(
            str(json_file),
            'r',
            encoding='utf-8'
        ) as file:

            data = json.load(file)

    except (
        IOError,
        ValueError
    ):

        return JsonResponse(
            {
                'blogs': []
            },
            status=500
        )

    return JsonResponse(data)


# ==========================================================
# BLOG DETAIL
# ==========================================================

def blog_detail(request, slug):

    json_file = (
        Path(settings.BASE_DIR)
        / 'data'
        / 'blog.json'
    )

    if not json_file.exists():

        raise Http404(
            'blog.json not found'
        )

    try:

        with open(
            str(json_file),
            'r',
            encoding='utf-8'
        ) as file:

            data = json.load(file)

    except (
        IOError,
        ValueError
    ) as error:

        raise Http404(
            'Could not read blog.json: {}'.format(
                error
            )
        )

    blogs = data.get(
        'blogs',
        []
    )

    if not isinstance(
        blogs,
        list
    ):

        raise Http404(
            "blog.json 'blogs' must be a list"
        )

    requested_slug = str(
        slug
    ).strip().lower()

    blog = None

    for item in blogs:

        if not isinstance(
            item,
            dict
        ):
            continue

        item_slug = str(
            item.get(
                'slug',
                ''
            )
        ).strip().lower()

        if item_slug == requested_slug:

            if item.get(
                'status'
            ) != 'publish':

                raise Http404(
                    'Blog post is not published'
                )

            blog = item
            break

    if blog is None:

        raise Http404(
            'Blog post not found'
        )

    article_schema = blog.get(
        'article_schema',
        {}
    )

    faq_schema = blog.get(
        'faq_schema',
        {}
    )

    # Other posts to link to at the end of this post (internal links
    # help Google find and rank every post).
    related_posts = [
        post for post in _load_published_blogs()
        if post['url'] != '/' + requested_slug + '/'
    ][:3]

    context = {
        'blog': blog,

        'related_posts': related_posts,

        # Only print schema when the post has it. json.dumps({}) gives
        # "{}", which would print an empty schema block.
        'article_schema': json.dumps(
            article_schema,
            ensure_ascii=False
        ) if article_schema else '',

        'faq_schema': json.dumps(
            faq_schema,
            ensure_ascii=False
        ) if faq_schema else '',
    }

    return render(
        request,
        'blogdetail.html',
        context
    )


# ==========================================================
# WHATSAPP INQUIRY
# ==========================================================

@require_POST
def whatsapp_inquiry(request):

    name = request.POST.get(
        'name',
        ''
    ).strip()

    message = request.POST.get(
        'message',
        ''
    ).strip()

    mobile = request.POST.get(
        'mobile',
        ''
    ).strip()

    # ------------------------------------------------------
    # VALIDATION
    # ------------------------------------------------------

    if not name:

        return JsonResponse(
            {
                'status': 'error',
                'message': 'Please enter your name.'
            },
            status=400
        )

    if not message:

        return JsonResponse(
            {
                'status': 'error',
                'message': 'Please enter a message.'
            },
            status=400
        )

    if not mobile:

        return JsonResponse(
            {
                'status': 'error',
                'message': 'Please enter your mobile number.'
            },
            status=400
        )

    if (
        not mobile.isdigit()
        or len(mobile) != 10
        or mobile[0] not in '6789'
    ):

        return JsonResponse(
            {
                'status': 'error',
                'message': 'Please enter a valid 10-digit mobile number.'
            },
            status=400
        )

    # ------------------------------------------------------
    # EMAIL SETTINGS
    # ------------------------------------------------------

    default_from_email = getattr(
        settings,
        'DEFAULT_FROM_EMAIL',
        ''
    )

    contact_emails = getattr(
        settings,
        'CONTACT_EMAILS',
        []
    )

    if not default_from_email:

        return JsonResponse(
            {
                'status': 'error',
                'message': 'Email service is not configured.'
            },
            status=500
        )

    if not contact_emails:

        return JsonResponse(
            {
                'status': 'error',
                'message': 'Email recipient is not configured.'
            },
            status=500
        )

    if isinstance(
        contact_emails,
        str
    ):

        contact_emails = [
            contact_emails
        ]

    # ------------------------------------------------------
    # EMAIL
    # ------------------------------------------------------

    subject = (
        'Nikam New WhatsApp Inquiry - '
        + name
    )

    email_body = """
Nikam New WhatsApp Inquiry
========================================

Name:
{}


Mobile:
+91 {}


Message:
{}


========================================
Sent from Nikam Engineering website.
""".format(
        name,
        mobile,
        message
    )

    try:

        email = EmailMessage(
            subject=subject,
            body=email_body,
            from_email=default_from_email,
            to=contact_emails
        )

        email.send(
            fail_silently=False
        )

        return JsonResponse(
            {
                'status': 'success',
                'message': 'Inquiry sent successfully.'
            }
        )

    except Exception as error:

        print(
            'WHATSAPP SMTP ERROR:',
            repr(error)
        )

        return JsonResponse(
            {
                'status': 'error',
                'message': 'Unable to send email. '
                           'Please try again later.'
            },
            status=500
        )
        
# ==========================================================
# POPUP ENQUIRY FORM
# ==========================================================



@require_POST
def form_popup(request):
    requirement = request.POST.get('requirement', '').strip()
    phone = request.POST.get('phone', '').strip()
    email = request.POST.get('email', '').strip()
    whatsapp = request.POST.get('whatsapp', 'No').strip()
    captcha_token = request.POST.get(
        'g-recaptcha-response', ''
    ).strip()

    # Validate requirement
    if not requirement:
        return HttpResponse(
            'Please enter your requirement.',
            status=400
        )

    if len(requirement) > 5000:
        return HttpResponse(
            'Requirement is too long.',
            status=400
        )

    # Validate mobile number
    if not re.match(r'^[6-9][0-9]{9}$', phone):
        return HttpResponse(
            'Please enter a valid 10 digit mobile number.',
            status=400
        )

    # Validate email address
    if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
        return HttpResponse(
            'Please enter a valid email address.',
            status=400
        )

    # Validate WhatsApp consent
    if whatsapp != 'Yes':
        return HttpResponse(
            'Please confirm WhatsApp contact.',
            status=400
        )

    # Validate CAPTCHA token
    if not captcha_token:
        return HttpResponse(
            'Please complete the CAPTCHA verification.',
            status=400
        )

    # Read CAPTCHA secret from settings.py
    secret_key = getattr(
        settings,
        'RECAPTCHA_SECRET_KEY',
        ''
    )

    if not secret_key:
        logger.error('RECAPTCHA_SECRET_KEY is not configured.')
        return HttpResponse(
            'CAPTCHA configuration is missing.',
            status=500
        )

    # Verify CAPTCHA with Google
    try:
        payload = urllib.parse.urlencode({
            'secret': secret_key,
            'response': captcha_token,
            'remoteip': request.META.get('REMOTE_ADDR', '')
        }).encode('utf-8')

        google_request = urllib.request.Request(
            'https://www.google.com/recaptcha/api/siteverify',
            data=payload
        )

        with urllib.request.urlopen(
            google_request,
            timeout=10
        ) as google_response:
            verification = json.loads(
                google_response.read().decode('utf-8')
            )

        if not verification.get('success', False):
            logger.warning(
                'Google reCAPTCHA verification failed: %s',
                verification.get('error-codes', [])
            )
            return HttpResponse(
                'CAPTCHA verification failed. Please try again.',
                status=400
            )

    except Exception:
        logger.exception('Google reCAPTCHA verification error.')
        return HttpResponse(
            'Unable to verify CAPTCHA. Please try again.',
            status=502
        )

    
    # Get popup enquiry recipient from settings.py
    recipient = getattr(
        settings,
        'POPUP_ENQUIRY_EMAIL',
        ''
    )

    if isinstance(recipient, str):
        recipient = [recipient] if recipient.strip() else []

    if not recipient:
        logger.error('POPUP_ENQUIRY_EMAIL is not configured.')
        return HttpResponse(
            'Enquiry email is not configured.',
            status=500
        )

    subject = 'New Website Enquiry - Nikam Engineering'

    email_body = (
        'A new enquiry was submitted through the website popup.\n\n'
        'Requirement:\n{}\n\n'
        'Mobile Number: +91 {}\n'
        'Email Address: {}\n'
        'WhatsApp Contact: {}\n'
    ).format(
        requirement,
        phone,
        email,
        whatsapp
    )

    # Send enquiry email
    try:
        mail = EmailMessage(
            subject=subject,
            body=email_body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=recipient,
            reply_to=[email]
        )

        mail.send(fail_silently=False)

        return HttpResponse(
            'success',
            content_type='text/plain'
        )

    except Exception:
        logger.exception(
            'Unable to send popup enquiry email.'
        )
        return HttpResponse(
            'Unable to send enquiry. Please try again.',
            status=500
        )