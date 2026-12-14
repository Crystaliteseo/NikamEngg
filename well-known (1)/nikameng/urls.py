from django.contrib import admin
from django.urls import path

from app_nikameng import views


urlpatterns = [

    path(
        '',
        views.home,
        name='home'
    ),

    path(
        'about-us-oil-extraction-machine/',
        views.about,
        name='about'
    ),

    path(
        'history-wooden-oil-ghani-machine/',
        views.history,
        name='history'
    ),

    path(
        'objective/',
        views.objective,
        name='objective'
    ),

    path(
        'infrastructure/',
        views.infrastructure,
        name='infrastructure'
    ),

    path(
        'why-choose-us/',
        views.whychooseus,
        name='why-choose-us'
    ),

    path(
        'directors/',
        views.directors,
        name='directors'
    ),

    path(
        'oil-ghani-machine/',
        views.oilghanimachine,
        name='oil-ghani-machine'
    ),

    path(
        'gallery/',
        views.gallery,
        name='gallery'
    ),

    path(
        'youtube/',
        views.youtube,
        name='youtube'
    ),

    path(
        'certification/',
        views.certification,
        name='certification'
    ),

    path(
        'chat-with-us.html',
        views.chat_with_us,
        name='chat-with-us'
    ),

    path(
        'sitemap.xml',
        views.sitemap_xml,
        name='sitemap-xml'
    ),

    path(
        'blog/',
        views.blog,
        name='blog'
    ),

    path(
        'api/blogs/',
        views.blogs_api,
        name='blogs-api'
    ),

    path(
        'contact/',
        views.contact,
        name='contact'
    ),

  
 path('whatsapp-inquiry/', views.whatsapp_inquiry, name='whatsapp_inquiry'),

     path("form-popup/", views.form_popup, name="form_popup"),

    path('admin/', admin.site.urls),

    # Must stay LAST: it matches any single-segment URL
    path('<slug:slug>/', views.blog_detail, name='blogdetail'),
   

]