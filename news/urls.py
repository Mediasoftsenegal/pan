from django.conf import settings
from django.urls import path
from django.conf.urls.static import static
from .import views

app_name = 'news'

urlpatterns = [
    # English
    path('', views.homes, name='home'),
    # path('ongoing_project',views.ongoing_project_view, name='ongoing_project'),
    path('who_are_we',views.who_are_we_view, name='who_are_we'),
    path('partners',views.partners_view, name='partners'),
    path('publications/reports',views.reports_view, name='reports'),
    path('publications/prints',views.prints_view, name='prints'),
    path('publications/environmental_serie',views.environmental_serie_view, name='environmental_serie'),
    path('publications/press_release',views.press_release_view, name='press_release'),
    path('news/news', views.news_list, name='news'),
    path('news/<slug:slug>/', views.news_detail, name='detail'),
    path('contact',views.contact_view, name='contact'),
    path('recherche/', views.recherche, name='recherche'),
    path('search/', views.search, name='search'),
    path('recherche/ajax/', views.recherche_ajax, name='recherche_ajax'),
    path('search/ajax/', views.recherche_ajax, name='search_ajax'),
    path('subscribe-mailchimp/', views.subscribe_to_mailchimp, name='subscribe_mailchimp'),
    path('ongoing_project', views.projet_list_en, name='ongoing_project'),
    path('ongoing_project/<int:pk>/', views.projet_detail_en, name='projet_detail_en'),
    # Frensh
    path('accueil',views.accueil_view, name='accueil'),
    path('a_propos',views.a_propos_view, name='a_propos'),
    # path('projet_programmes',views.projet_programmes_view, name='projets_et_programmes'),
    path('projet_programmes', views.projet_list, name='projets_et_programmes'),
    path('projet_programmes/<int:pk>/', views.projet_detail, name='projet_detail'),
    path('partenaires',views.partenaires_view, name='partenaires'),
    path('publications/rapports',views.rapports_view, name='rapports'),
    path('publications/affiches_posters',views.affiches_posters_view, name='Affiches_posters'),
    path('publications/series_education_environ',views.series_education_environ_view, name='series_education_environ'),
    path('actualites/actualites', views.actualites_views, name='actualites'),
    path('actualites/<slug:slug>/', views.article, name='article'),
    path('contact_fr',views.contactfr_view, name='contact_fr'),
   
   # ...
    path('media-browser/', views.media_browser_view, name='media_browser'),
    path('media-browser/upload/', views.media_upload_view, name='media_upload'),
    # URLs pour Galerie
    path('galerie/', views.galerie_view, name='galerie'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

