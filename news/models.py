from django.db import models
from django.utils.timezone import now
from django.utils.translation import gettext_lazy as _
from django.utils.translation import get_language
from tinymce.models import HTMLField
from parler.models import TranslatableModel, TranslatedFields
from django.utils.text import slugify
from django.core.validators import FileExtensionValidator
from tinymce.models import HTMLField


# Create your models here.

class Categorie(models.Model):
    nom = models.CharField("Nom", max_length=100)
    tags = models.CharField(
        "Tags associés (séparés par une virgule)", 
        max_length=200,
        help_text="Ex: Actualités,News"
    )

    def __str__(self):
        return self.nom

    def get_tags_list(self):
        """Retourne les tags sous forme de liste"""
        return [tag.strip() for tag in self.tags.split(",")]

class auteur(models.Model):
    nomauteur = models.CharField(max_length=155)
    photo = models.ImageField(upload_to='images/auteurs/')
    profil = models.CharField(max_length=255)
    
    def __str__(self):
       return self.nomauteur

class News(TranslatableModel):
    translations = TranslatedFields(
         title=models.CharField(_("Titre (Français)"),max_length=255),
         title_en=models.CharField(_("Title (English)"),max_length=255, blank=True, null=True), 
         content=HTMLField(_("Content(English)")),
         content_en=HTMLField(_("Contenu(Français)"), blank=True, null=True),
         
    )
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    
    def save(self, *args, **kwargs): 
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    published_date = models.DateTimeField(_("Date de publication"), null=True)
    updated_date = models.DateTimeField(_("Date de mise à jour"), null=True)
    is_published = models.BooleanField(_("Publié"), default=True)
    image = models.ImageField(_("Image Taille : 800 X 400"), upload_to='news/', blank=True, null=True)
    

    categorie = models.ForeignKey(
        Categorie, 
        on_delete=models.CASCADE,
        blank=True, 
        null=True,
        verbose_name="Catégorie"
        )
    
    auteur = models.ForeignKey(
        auteur, 
        on_delete=models.CASCADE,
        blank=True, 
        null=True)
    
    class Meta:
        verbose_name = _("News")
        verbose_name_plural = _("News")
        ordering = ['-published_date']
        
    
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
            from django.urls import reverse
            return reverse('News_detail', args=[self.slug])
    
    def get_title(self):
        current_language = get_language()
        return self.title if current_language == 'fr' else self.title_en
    
    def get_content(self):
        current_language = get_language()
        return self.content if current_language == 'fr' else self.content_en

    
class Documents(models.Model):
    titredoc = models.CharField(max_length=200)
    fichier = models.FileField(upload_to='documents/')
    date_upload = models.DateField(auto_now_add=True)
    categoriedoc = models.CharField(max_length=100,choices=[
        ('rapports', 'Rapports'),
        ('reports', 'Reports'),
        ('documents', 'Documents'),
        ('studies', 'Studies'),
        ('briefing', 'Briefing'),
    ])
    est_public = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.titredoc}"
    
class Carrousels(models.Model):
    titre = models.CharField(max_length=200, verbose_name="Titre", blank=True,null=True)
    title = models.CharField(max_length=200, verbose_name="Title", blank=True,null=True)
    sous_titre = models.CharField(max_length=300, verbose_name="Sous-titre", blank=True)
    subtitle = models.CharField(max_length=300, verbose_name="Sous-titre", blank=True,null=True)
    sous_titresecondaire = models.CharField(max_length=300, verbose_name="Sous-titre secondaire", blank=True)  
    secondary_title = models.CharField(max_length=300, verbose_name="Secondary title", blank=True,null=True)
    order = models.PositiveIntegerField(verbose_name="Ordre d'affichage", default=0,null=True, blank=True) 
    image = models.ImageField(
        upload_to='carrousel/',
        verbose_name="Image",
        help_text="Dimensions recommandées: 1500x788 pixels",
       
    )
    publie = models.BooleanField(default=True, verbose_name="Publié")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Carrousel"
        verbose_name_plural = "Carrousels"
        ordering = ['-date_creation']

    def __str__(self):
        return self.titre

    def save(self, *args, **kwargs):
        if self.image:
            from PIL import Image
            import os
            from django.core.files.uploadedfile import InMemoryUploadedFile
            from io import BytesIO

            img = Image.open(self.image)
            self.largeur_image = 1500
            self.hauteur_image = 788
            
            if img.size != (1500, 788):
                img = img.resize((1500, 788), Image.Resampling.LANCZOS)
                
                output = BytesIO()
                img.save(output, format='JPEG', quality=90)
                output.seek(0)
                
                self.image = InMemoryUploadedFile(
                    output,
                    'ImageField',
                    f"{self.image.name.split('.')[0]}.jpg",
                    'image/jpeg',
                    output.getbuffer().nbytes,
                    None
                )
        
        super().save(*args, **kwargs)

class Projet(models.Model):
    titre = models.CharField(max_length=200, verbose_name="Titre du projet")
    title = models.CharField(max_length=200, verbose_name="Project Title", null=True,blank=True )
    description = HTMLField(verbose_name="Description du projet", help_text="Utilisez l'éditeur TinyMCE",null=True,blank=True)
    description_en = HTMLField(verbose_name="Description of the project (English)", help_text="Use the TinyMCE editor",null=True,blank=True)
    photo = models.ImageField(
        upload_to='projets/',
        verbose_name="Photo du projet",
        help_text="Dimensions recommandées: 430x245 pixels",
        width_field='largeur_photo',
        height_field='hauteur_photo'
    )
    largeur_photo = models.PositiveIntegerField(default=430, editable=False)
    hauteur_photo = models.PositiveIntegerField(default=245, editable=False)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Projet"
        verbose_name_plural = "Projets"
        ordering = ['-date_creation']

    def __str__(self):
        return self.titre

    def save(self, *args, **kwargs):
    # Vérifier si une nouvelle image est fournie
        if self.photo and self._state.adding or (self.pk and self.photo != self.__class__.objects.get(pk=self.pk).photo):
            try:
                from PIL import Image
                from django.core.files.uploadedfile import InMemoryUploadedFile
                from io import BytesIO
                
                # Ouvrir l'image
                self.photo.seek(0)
                img = Image.open(self.photo)
                
                # Redimensionner
                img = img.resize((430, 245), Image.Resampling.LANCZOS)
                
                if img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')
                
                # Sauvegarder
                output = BytesIO()
                img.save(output, format='JPEG', quality=85)
                output.seek(0)
                
                # Remplacer l'image
                name_parts = self.photo.name.split('.')
                new_filename = f"{'.'.join(name_parts[:-1])}.jpg"
                
                self.photo = InMemoryUploadedFile(
                    output,
                    'ImageField',
                    new_filename,
                    'image/jpeg',
                    output.getbuffer().nbytes,
                    None
                )
                
                self.largeur_photo = 430
                self.hauteur_photo = 245
                
            except Exception as e:
                print(f"Erreur de redimensionnement: {e}")
        
        super().save(*args, **kwargs)

class Galerie(models.Model):
    titre = models.CharField(max_length=200, verbose_name="Titre de l'activité")
    title = models.CharField(max_length=200, verbose_name="Title of the activity", blank=True, null=True)
    photo = models.ImageField(
        upload_to='galerie/',
        verbose_name="Photo",
        help_text="Taille normalisée: 600x700 pixels"
    )
    description = models.TextField(verbose_name="Description", blank=True)  
    description_en = models.TextField(verbose_name="Description (English)", blank=True, null=True)  
    date_activite = models.DateField(verbose_name="Date de l'activité")
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Galerie"
        verbose_name_plural = "Galerie"
        ordering = ['-date_activite']

    def __str__(self):
        return f"{self.titre} - {self.date_activite}"

    def save(self, *args, **kwargs):
        if self.photo and hasattr(self.photo.file, 'content_type'):
            from PIL import Image
            from django.core.files.uploadedfile import InMemoryUploadedFile
            from io import BytesIO

            self.photo.seek(0)
            img = Image.open(self.photo)
            img.load()

            if img.size != (600, 700):
                img = img.resize((600, 700), Image.Resampling.LANCZOS)
                if img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')
                output = BytesIO()
                img.save(output, format='JPEG', quality=85)
                output.seek(0)
                self.photo = InMemoryUploadedFile(
                    output,
                    'ImageField',
                    f"{self.photo.name.split('.')[0]}.jpg",
                    'image/jpeg',
                    output.getbuffer().nbytes,
                    None
                )
        # ← Toujours sauvegarder, que l’image ait été redimensionnée ou non
        super().save(*args, **kwargs)