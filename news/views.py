from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.utils.translation import get_language
from parler.models import TranslatableModel
from django.core.paginator import Paginator,EmptyPage, PageNotAnInteger
from .models import News,Documents,Categorie,auteur, Carrousels, Projet, Galerie
from django.db.models import Q
from django.conf import settings
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Carrousels, Projet, Galerie
import os
import requests
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from itertools import groupby
import mimetypes
from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse, HttpResponseBadRequest
from django.core.files.storage import FileSystemStorage

IMAGE_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg')
VIDEO_EXTENSIONS = ('.mp4', '.webm', '.ogg', '.mov')
ALLOWED_EXTENSIONS = IMAGE_EXTENSIONS + VIDEO_EXTENSIONS

MEDIA_BROWSER_ROOT = 'uploads'  # sous-dossier de MEDIA_ROOT exposé au browser
# Create your views here

def homes(request):
    last_news = News.objects.all().distinct().order_by('-published_date')[:4]
    project_list = Projet.objects.all().order_by('-date_creation')[:3]
    carrousels_list = Carrousels.objects.filter(publie=True).order_by('order')
    galery_photos = Galerie.objects.all().order_by('-date_activite')[:4]
    tot_slides = carrousels_list.count()

    return render(request,'home.html', {'last_news':last_news, 'project_list': project_list, 'carrousels': carrousels_list, 'galery_photos': galery_photos, 'total_slides': range(tot_slides)})

def who_are_we_view(request):
    return render(request,'en/who_are_we.html')

def ongoing_project_view(request):
    return render(request,'en/ongoing_project.html')

def partners_view(request):
    return render(request,'en/partners.html')

def reports_view(request):
    documents = Documents.objects.filter(est_public=True).order_by('-date_upload')
    return render(request,'en/publications/reports.html',{'documents': documents})

def prints_view(request):
    return render(request,'en/publications/prints_and_posters.html')

def environmental_serie_view(request):
    return render(request,'en/publications/environmental_serie.html')

def press_release_view(request):
    return render(request,'en/publications/press_release.html')

def news_list(request):
    news_all = News.objects.language().filter(is_published=True).order_by('-published_date')
    paginator = Paginator(news_all, 6)  # 6 articles par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'en/news/news.html', {'page_obj': page_obj})

def news_detail(request,slug):
    # Retrieves the selected item
    article = get_object_or_404(News,slug=slug)

     # Retrieves the last 5 items (excluding the current item)
    last_articles = News.objects.exclude(id=article.id)\
                                   .order_by('-published_date')[:5]
    
    context = {
        'article': article,
        'derniers_articles': last_articles
    }

    return render(request, 'en/news/single.html', context)

def contact_view(request):
    return render(request,'en/contact.html')
# French views
def accueil_view(request):
    nouvelles = News.objects.all().distinct().order_by('-published_date')[:4]
    projet_list = Projet.objects.all().order_by('-date_creation')[:3]
    carrousel_list = Carrousels.objects.filter(publie=True).order_by('order')
    galerie_photos = Galerie.objects.all().order_by('titre', '-date_activite')[:4]
    total_slides = carrousel_list.count()

    return render(request,'accueil.html', {'nouvelles':nouvelles, 'projet_list': projet_list, 'carrousels': carrousel_list, 'galerie_photos': galerie_photos, 'total_slides': range(total_slides)})

def a_propos_view(request):
    return render(request,'fr/a_propos.html')

def projet_programmes_view(request):
    return render(request,'fr/projets_et_programmes.html')

def partenaires_view(request):
    return render(request,'fr/partenaires.html')

def galerie_view(request):
    galerie_photos = Galerie.objects.all().order_by('titre', '-date_activite')
    return render(request,'fr/galerie.html', {'galerie_photos': galerie_photos})

def actualites_views(request):
    actus = News.objects.language().filter(is_published=True).order_by('-published_date')
    paginator = Paginator(actus, 6)  # 6 articles par page
    page_number = request.GET.get('page')
    result = paginator.get_page(page_number)

    return render(request, 'fr/actualites/actualites.html', {'result': result})

def article(request, slug):
    # Récupère l'article sélectionné
    article_det = get_object_or_404(News,slug=slug)
    # Récupère les 5 derniers articles (excluant l'article actuel)
    dernier_article = News.objects.exclude(id=article_det.id)\
                                   .order_by('-published_date')[:5]
    
    context = {
        'article_det': article_det,
        'dernier_article': dernier_article
    }

    return render(request, 'fr/actualites/article.html', context)

def _safe_join(base, *paths):
    """Empêche toute sortie du dossier racine via ../ etc."""
    final = os.path.abspath(os.path.join(base, *paths))
    if not final.startswith(os.path.abspath(base)):
        raise ValueError("Chemin invalide")
    return final

@staff_member_required
def media_browser_view(request):
    """Affiche la page du media browser (HTML autonome pour la popup TinyMCE)."""
    root = os.path.join(settings.MEDIA_ROOT, MEDIA_BROWSER_ROOT)
    os.makedirs(root, exist_ok=True)

    current_rel = request.GET.get('dir', '').strip('/')
    try:
        current_abs = _safe_join(root, current_rel)
    except ValueError:
        current_abs = root
        current_rel = ''

    if not os.path.isdir(current_abs):
        current_abs = root
        current_rel = ''

    folders = []
    files = []

    for entry in sorted(os.listdir(current_abs)):
        full_path = os.path.join(current_abs, entry)
        if os.path.isdir(full_path):
            folders.append(entry)
        elif entry.lower().endswith(ALLOWED_EXTENSIONS):
            rel_path = os.path.join(MEDIA_BROWSER_ROOT, current_rel, entry).replace(os.sep, '/')
            url = settings.MEDIA_URL + rel_path
            is_video = entry.lower().endswith(VIDEO_EXTENSIONS)
            files.append({'name': entry, 'url': url, 'is_video': is_video})

    parent_rel = '/'.join(current_rel.split('/')[:-1]) if current_rel else None

    context = {
        'current_dir': current_rel,
        'parent_dir': parent_rel,
        'folders': folders,
        'files': files,
        'filetype': request.GET.get('filetype', ''),  # 'image' ou 'media', envoyé par TinyMCE
    }
    return render(request, 'media_browser/browser.html', context)
@staff_member_required
@csrf_exempt  # le formulaire dans la popup envoie son propre token CSRF (voir template) ; vous pouvez retirer ce decorator si vous gérez le header X-CSRFToken
def media_upload_view(request):
    """Reçoit un upload de fichier (AJAX) et l'enregistre dans le dossier courant."""
    if request.method != 'POST' or 'file' not in request.FILES:
        return HttpResponseBadRequest("Requête invalide")

    uploaded_file = request.FILES['file']
    ext = os.path.splitext(uploaded_file.name)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return JsonResponse({'error': 'Extension non autorisée'}, status=400)

    root = os.path.join(settings.MEDIA_ROOT, MEDIA_BROWSER_ROOT)
    current_rel = request.POST.get('dir', '').strip('/')
    try:
        target_dir = _safe_join(root, current_rel)
    except ValueError:
        return JsonResponse({'error': 'Dossier invalide'}, status=400)

    os.makedirs(target_dir, exist_ok=True)
    fs = FileSystemStorage(location=target_dir)
    filename = fs.save(uploaded_file.name, uploaded_file)

    rel_path = os.path.join(MEDIA_BROWSER_ROOT, current_rel, filename).replace(os.sep, '/')
    url = settings.MEDIA_URL + rel_path

    return JsonResponse({'success': True, 'url': url, 'name': filename})

def rapports_view(request):
    documents = Documents.objects.filter(est_public=True).order_by('-date_upload')
    return render(request,'fr/publications/rapports.html',{'documents': documents})

def affiches_posters_view(request):
    return render(request,'fr/publications/Affiches_et_posters.html')

def series_education_environ_view(request):
    return render(request,'fr/publications/series_education_environ.html')


def contactfr_view(request):
    return render(request,'fr/contact.html')

def recherche(request):
    query = request.GET.get('q', '')
    news_results = []
    categorie_results = []
    document_results = []
    total_count = 0
    
    if query:
        # Recherche dans News
        news_results = News.objects.filter(
            Q(translations__title__icontains=query) |
            Q(translations__content__icontains=query) |
            Q(translations__title_en__icontains=query) |
            Q(translations__content_en__icontains=query)
        ).distinct()
        
        # Recherche dans Categorie
        categorie_results = Categorie.objects.filter(
            Q(nom__icontains=query) |
            Q(tags__icontains=query)
        )
        
        # Recherche dans Documents
        document_results = Documents.objects.filter(
            Q(titredoc__icontains=query) |
            Q(categoriedoc__icontains=query)
        )
        
        # Calculer le total
        total_count = news_results.count() + categorie_results.count() + document_results.count()
        
        # Pour déboguer - Affiche dans la console Django
        print(f"Requête: {query}")
        print(f"News trouvés: {news_results.count()}")
        print(f"Catégories trouvées: {categorie_results.count()}")
        print(f"Documents trouvés: {document_results.count()}")
        print(f"Total: {total_count}")
    
    context = {
        'query': query,
        'news_results': news_results,
        'categorie_results': categorie_results,
        'document_results': document_results,
        'total_count': total_count,
    }
    
    return render(request, 'fr/resultats_recherche.html', context)

from django.http import JsonResponse

def recherche_ajax(request):
    query = request.GET.get('q', '')
    results = []
    
    if query and len(query) > 2:
        # Limiter le nombre de résultats pour l'AJAX
        articles = News.objects.filter(
            Q(translations__title__icontains=query) | Q(translations__content__icontains=query)
        )[:5]
        
        for article in articles:
            results.append({
                'titre': article.titre,
                'categorie': 'Article',
                'url': article.get_absolute_url()
            })
    
    return JsonResponse(results, safe=False)

def search(request):
    query = request.GET.get('q', '')
    news_results = []
    categorie_results = []
    document_results = []
    total_count = 0
    
    if query:
        # Recherche dans News
        news_results = News.objects.filter(
            Q(translations__title__icontains=query) |
            Q(translations__content__icontains=query) |
            Q(translations__title_en__icontains=query) |
            Q(translations__content_en__icontains=query)
        ).distinct()
        
        # Recherche dans Categorie
        categorie_results = Categorie.objects.filter(
            Q(nom__icontains=query) |
            Q(tags__icontains=query)
        )
        
        # Recherche dans Documents
        document_results = Documents.objects.filter(
            Q(titredoc__icontains=query) |
            Q(categoriedoc__icontains=query)
        )
        
        # Calculer le total
        total_count = news_results.count() + categorie_results.count() + document_results.count()
        
        # Pour déboguer - Affiche dans la console Django
        print(f"Query: {query}")
        print(f"News found: {news_results.count()}")
        print(f"Categories found: {categorie_results.count()}")
        print(f"Documents found: {document_results.count()}")
        print(f"Total: {total_count}")
    
    context = {
        'query': query,
        'news_results': news_results,
        'categorie_results': categorie_results,
        'document_results': document_results,
        'total_count': total_count,
    }
    
    return render(request, 'en/results_search.html', context)

from django.http import JsonResponse

def search_ajax(request):
    query = request.GET.get('q', '')
    results = []
    
    if query and len(query) > 2:
        # Limiter le nombre de résultats pour l'AJAX
        articles = News.objects.filter(
            Q(translations__title__icontains=query) | Q(translations__content__icontains=query)
        )[:5]
        
        for article in articles:
            results.append({
                'title': article.titre,
                'categorie': 'Article',
                'url': article.get_absolute_url()
            })
    
    return JsonResponse(results, safe=False)


@csrf_exempt
@require_http_methods(["POST"])
def subscribe_to_mailchimp(request):
    """Inscrit un email à Mailchimp"""
    try:
        data = json.loads(request.body)
        email = data.get('email')
        
        if not email:
            return JsonResponse({'error': 'Email requis'}, status=400)
        
        # Récupérer la configuration depuis settings.py
        MAILCHIMP_API_KEY = settings.MAILCHIMP_API_KEY
        MAILCHIMP_AUDIENCE_ID = settings.MAILCHIMP_AUDIENCE_ID
        DATACENTER = settings.MAILCHIMP_DATACENTER
        
        # URL de l'API Mailchimp
        url = f'https://{DATACENTER}.api.mailchimp.com/3.0/lists/{MAILCHIMP_AUDIENCE_ID}/members/'
        
        # Données du membre
        member_data = {
            'email_address': email,
            'status': 'subscribed',
            'status_if_new': 'subscribed'
        }
        
        # En-têtes de la requête
        headers = {
            'Authorization': f'apikey {MAILCHIMP_API_KEY}',
            'Content-Type': 'application/json'
        }
        
        # Envoyer la requête à Mailchimp
        response = requests.post(url, json=member_data, headers=headers)
        
        if response.status_code == 200:
            return JsonResponse({'success': True, 'message': 'Merci pour votre inscription !'})
        elif response.status_code == 400:
            error_data = response.json()
            if 'already a list member' in str(error_data):
                return JsonResponse({'success': False, 'message': 'Cet email est déjà inscrit à notre newsletter.'})
            return JsonResponse({'success': False, 'message': 'Erreur lors de l\'inscription.'})
        else:
            return JsonResponse({'success': False, 'message': 'Erreur serveur. Veuillez réessayer plus tard.'})
            
    except Exception as e:
        return JsonResponse({'success': False, 'message': 'Erreur de connexion. Veuillez réessayer.'}, status=500)
    
# Vues pour Carrousel


# Vues pour Projet
# Version fonctionnelle alternative pour la liste
def projet_list(request):
    projets = Projet.objects.all().order_by('-date_creation')
    paginator = Paginator(projets, 9)
    
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'fr/projets_et_programmes.html', {
        'projets': page_obj,
        'page_obj': page_obj
    })

# Version fonctionnelle alternative pour le détail
def projet_detail(request, pk):
    print(f"ID reçu : {pk}")  # Débogage
    projet = get_object_or_404(Projet, pk=pk)
    print(f"Projet trouvé : {projet.titre}")  # Débogage
    return render(request, 'fr/projet_detail.html', {
        'projet': projet
    })

def projet_list_en(request):
    projets = Projet.objects.all().order_by('-date_creation')
    paginator = Paginator(projets, 9)
    
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'en/ongoing_project.html', {
        'projets_en': page_obj,
        'page_obj_en': page_obj
    })

# Version fonctionnelle alternative pour le détail
def projet_detail_en(request, pk):
    print(f"ID reçu : {pk}")  # Débogage
    projet = get_object_or_404(Projet, pk=pk)
    print(f"Projet trouvé : {projet.titre}")  # Débogage
    return render(request, 'en/projet_detail.html', {
        'projet': projet
    })


# Vues pour Galerie
def galerie_view(request):
    """
    Regroupe les photos par titre.
    Pour chaque groupe : vignette = photo la plus récente (date_activite max),
    et liste complète des photos du groupe pour la modale.
    La pagination s'applique sur les GROUPES (pas les photos individuelles).
    """
    toutes_photos = Galerie.objects.all().order_by('titre', '-date_activite')

    groupes = []
    for titre, photos_iter in groupby(toutes_photos, key=lambda p: p.titre):
        photos = list(photos_iter)
        vignette = photos[0]
        groupes.append({
            'titre': titre,
            'vignette': vignette,
            'photos': photos,
            'count': len(photos),
        })

    groupes.sort(key=lambda g: g['vignette'].date_activite, reverse=True)

    paginator = Paginator(groupes, 9)  # 9 groupes par page (grille 3x3)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'fr/galerie.html', {'page_obj': page_obj})