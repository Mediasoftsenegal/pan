from django import forms
from django.contrib import admin
from parler.admin import TranslatableAdmin
from .models import News, Categorie,Documents,auteur, Carrousels, Projet, Galerie
from tinymce.widgets import TinyMCE
from django.utils.html import format_html
from django.db import models

# Register your models here.
class NewsAdmin(TranslatableAdmin):
    list_display = ('title', 'title_en','published_date', 'is_published','categorie','image','auteur','slug','display_tags')
    list_filter = ('is_published', 'published_date','categorie')
    search_fields = ('translations__title', 'translations__content','translations__slug','categorie__nom')
    
    formfield_overrides = {
        models.TextField: {'widget': TinyMCE()},
    }

    def display_tags(self, obj):
        """Affiche les tags de la catégorie dans l'admin"""
        return obj.categorie.get_tags_list()
    display_tags.short_description = "Tags associés"

    
admin.site.register(News, NewsAdmin)

@admin.register(Categorie)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("nom", "tags")
    search_fields = ("nom", "tags")

class auteurAdmin(admin.ModelAdmin):
    list_display = ('nomauteur','photo')
    search_fields = ('nomauteur','profil')

admin.site.register(auteur, auteurAdmin)


class DocumentsAdmin(admin.ModelAdmin):
    list_display =('titredoc', 'categoriedoc', 'date_upload', 'est_public', 'lien_telechargement')
    list_filter = ('categoriedoc', 'est_public')
    search_fields = ('titredoc',)
    date_hierarchy = 'date_upload'

    def lien_telechargement(self,obj):
        if obj.fichier:
            return format_html('<a href="{}">Télécharger</a>',obj.fichier.url)
        return "-"
    lien_telechargement.short_description = 'Lien'
    
admin.site.register(Documents, DocumentsAdmin)

@admin.register(Carrousels)
class CarrouselsAdmin(admin.ModelAdmin):
    list_display = ['titre', 'sous_titre', 'sous_titresecondaire','title','subtitle','secondary_title','image', 'order','publie', 'date_creation']
    list_filter = ['publie', 'date_creation']
    search_fields = ['titre', 'sous_titre','title','subtitle']
    readonly_fields = ['date_creation', 'date_modification']
    fieldsets = (
        ('Contenu', {
            'fields': ('titre', 'sous_titre', 'sous_titresecondaire','title','subtitle','secondary_title', 'image', 'order','publie')
        }),
       
        ('Dates', {
            'fields': ('date_creation', 'date_modification'),
            'classes': ('collapse',)
        }),
    )

@admin.register(Projet)
class ProjetAdmin(admin.ModelAdmin):
    list_display = ['titre','title','description','description_en','date_creation']
    search_fields = ['titre','title']
    readonly_fields = ['largeur_photo', 'hauteur_photo', 'date_creation', 'date_modification']

@admin.register(Galerie)
class GalerieAdmin(admin.ModelAdmin):
    list_display = ['titre','title','photo', 'date_activite', 'date_creation']
    list_filter = ['date_activite']
    search_fields = ['titre', 'description','title', 'description_en']
    fields = ['titre', 'photo', 'description','title', 'description_en', 'date_activite']