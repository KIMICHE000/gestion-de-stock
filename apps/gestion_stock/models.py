from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator
from decimal import Decimal


class Categorie(models.Model):
    """Catégorie de boissons (ex: Sodas, Jus, Eaux, Bières, etc.)"""
    nom = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nom

    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"
        ordering = ['nom']


class Boisson(models.Model):
    """Produit (boisson) en stock"""
    UNITE_CHOICES = [
        ('unite', 'Unité'),
        ('pack', 'Pack'),
        ('carton', 'Carton'),
        ('casier', 'Casier'),
    ]

    nom = models.CharField(max_length=200)
    categorie = models.ForeignKey(
        Categorie, 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name='boissons'
    )
    marque = models.CharField(max_length=100, blank=True)
    code_barre = models.CharField(max_length=50, blank=True, unique=True, null=True)
    
    # Prix
    prix_achat = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    prix_vente = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    
    # Stock
    quantite_stock = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Quantité actuellement en stock"
    )
    stock_minimum = models.IntegerField(
        default=5,
        validators=[MinValueValidator(0)],
        help_text="Seuil d'alerte pour réapprovisionnement"
    )
    stock_maximum = models.IntegerField(
        default=100,
        validators=[MinValueValidator(0)],
        help_text="Capacité maximale de stockage"
    )
    
    unite_mesure = models.CharField(
        max_length=20, 
        choices=UNITE_CHOICES, 
        default='unite'
    )
    volume = models.CharField(
        max_length=50, 
        blank=True,
        help_text="Ex: 50cl, 1L, 33cl"
    )
    
    # Informations supplémentaires
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='boissons/', blank=True, null=True)
    actif = models.BooleanField(default=True, help_text="Produit actif dans le catalogue")
    
    # Dates
    date_ajout = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.nom} - {self.volume}" if self.volume else self.nom

    # ========================================
    # PROPRIÉTÉS EXISTANTES
    # ========================================
    
    @property
    def en_rupture(self):
        """Vérifie si le stock est en dessous du minimum"""
        return self.quantite_stock <= self.stock_minimum

    @property
    def stock_critique(self):
        """Stock très bas (moins de la moitié du minimum)"""
        return self.quantite_stock <= (self.stock_minimum / 2)

    @property
    def benefice_unitaire(self):
        """Bénéfice par unité vendue"""
        return self.prix_vente - self.prix_achat

    @property
    def marge_pourcentage(self):
        """Marge bénéficiaire en pourcentage"""
        if self.prix_achat > 0:
            return ((self.prix_vente - self.prix_achat) / self.prix_achat) * 100
        return 0

    @property
    def valeur_stock(self):
        """Valeur totale du stock (prix d'achat)"""
        return self.quantite_stock * self.prix_achat

    # ========================================
    # NOUVELLES MÉTHODES POUR L'ANALYSE DE RENTABILITÉ
    # ========================================
    
    def capital_investi(self):
        """Capital investi = prix d'achat × quantité en stock"""
        return self.prix_achat * self.quantite_stock
    
    def chiffre_affaires_potentiel(self):
        """CA potentiel = prix de vente × quantité en stock"""
        return self.prix_vente * self.quantite_stock
    
    def benefice_potentiel(self):
        """Bénéfice potentiel = CA potentiel - capital investi"""
        return self.chiffre_affaires_potentiel() - self.capital_investi()
    
    def marge_unitaire(self):
        """Marge par unité = prix de vente - prix d'achat"""
        return self.prix_vente - self.prix_achat
    
    def pourcentage_marge(self):
        """Pourcentage de marge = (marge / prix achat) × 100"""
        if self.prix_achat > 0:
            return ((self.prix_vente - self.prix_achat) / self.prix_achat) * 100
        return 0
    
    def est_rentable(self):
        """Retourne True si la boisson est rentable"""
        return self.prix_vente > self.prix_achat
    
    def statut_rentabilite(self):
        """Retourne le statut : Bénéfice, Déficit ou Équilibre"""
        if self.prix_vente > self.prix_achat:
            return "Bénéfice"
        elif self.prix_vente < self.prix_achat:
            return "Déficit"
        else:
            return "Équilibre"

    class Meta:
        verbose_name = "Boisson"
        verbose_name_plural = "Boissons"
        ordering = ['nom']


class Client(models.Model):
    """Informations sur les clients (optionnel)"""
    nom = models.CharField(max_length=200)
    telephone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True, null=True)
    adresse = models.TextField(blank=True)
    type_client = models.CharField(
        max_length=20,
        choices=[
            ('particulier', 'Particulier'),
            ('entreprise', 'Entreprise'),
            ('revendeur', 'Revendeur'),
        ],
        default='particulier'
    )
    notes = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nom

    class Meta:
        verbose_name = "Client"
        verbose_name_plural = "Clients"
        ordering = ['nom']


class Vente(models.Model):
    """Enregistrement des ventes"""
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('payee', 'Payée'),
        ('annulee', 'Annulée'),
    ]

    MOYEN_PAIEMENT_CHOICES = [
        ('especes', 'Espèces'),
        ('mobile_money', 'Mobile Money'),
        ('carte', 'Carte bancaire'),
        ('cheque', 'Chèque'),
        ('credit', 'Crédit'),
    ]

    # Référence unique
    numero_vente = models.CharField(max_length=50, unique=True, editable=False)
    
    # Relations
    boisson = models.ForeignKey(
        Boisson, 
        on_delete=models.PROTECT,
        related_name='ventes'
    )
    client = models.ForeignKey(
        Client,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='achats'
    )
    
    # Détails de la vente
    quantite = models.IntegerField(validators=[MinValueValidator(1)])
    prix_unitaire = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    remise = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Remise en pourcentage"
    )
    
    # Paiement
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='payee')
    moyen_paiement = models.CharField(
        max_length=20,
        choices=MOYEN_PAIEMENT_CHOICES,
        default='especes'
    )
    
    # Informations complémentaires
    notes = models.TextField(blank=True)
    date_vente = models.DateTimeField(default=timezone.now)
    date_creation = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Générer un numéro de vente unique
        if not self.numero_vente:
            from datetime import datetime
            prefix = f"VTE{datetime.now().strftime('%Y%m%d')}"
            last_vente = Vente.objects.filter(
                numero_vente__startswith=prefix
            ).order_by('-numero_vente').first()
            
            if last_vente:
                last_num = int(last_vente.numero_vente[-4:])
                new_num = last_num + 1
            else:
                new_num = 1
            
            self.numero_vente = f"{prefix}{new_num:04d}"
        
        super().save(*args, **kwargs)
        
        # Déduire du stock si la vente est payée
        if self.statut == 'payee':
            self.boisson.quantite_stock -= self.quantite
            self.boisson.save()

    @property
    def montant_brut(self):
        """Montant avant remise"""
        return self.quantite * self.prix_unitaire

    @property
    def montant_remise(self):
        """Montant de la remise"""
        return (self.montant_brut * self.remise) / 100

    @property
    def montant_total(self):
        """Montant final après remise"""
        return self.montant_brut - self.montant_remise

    @property
    def benefice(self):
        """Bénéfice réalisé sur cette vente"""
        cout_achat = self.quantite * self.boisson.prix_achat
        return self.montant_total - cout_achat

    def __str__(self):
        return f"{self.numero_vente} - {self.boisson.nom} ({self.quantite})"

    class Meta:
        verbose_name = "Vente"
        verbose_name_plural = "Ventes"
        ordering = ['-date_vente']


class Approvisionnement(models.Model):
    """Enregistrement des approvisionnements/achats de stock"""
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('recu', 'Reçu'),
        ('partiel', 'Partiellement reçu'),
        ('annule', 'Annulé'),
    ]

    # Référence unique
    numero_appro = models.CharField(max_length=50, unique=True, editable=False)
    
    # Relations
    boisson = models.ForeignKey(
        Boisson,
        on_delete=models.PROTECT,
        related_name='approvisionnements'
    )
    fournisseur = models.CharField(
        max_length=200,
        blank=True,
        help_text="Nom du fournisseur"
    )
    
    # Détails
    quantite = models.IntegerField(validators=[MinValueValidator(1)])
    quantite_recue = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Quantité effectivement reçue"
    )
    prix_unitaire = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    
    # Statut et dates
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    date_commande = models.DateTimeField(default=timezone.now)
    date_reception = models.DateTimeField(null=True, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    
    # Informations complémentaires
    numero_facture = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)

    def save(self, *args, **kwargs):
        # Générer un numéro d'approvisionnement unique
        if not self.numero_appro:
            from datetime import datetime
            prefix = f"APP{datetime.now().strftime('%Y%m%d')}"
            last_appro = Approvisionnement.objects.filter(
                numero_appro__startswith=prefix
            ).order_by('-numero_appro').first()
            
            if last_appro:
                last_num = int(last_appro.numero_appro[-4:])
                new_num = last_num + 1
            else:
                new_num = 1
            
            self.numero_appro = f"{prefix}{new_num:04d}"
        
        super().save(*args, **kwargs)
        
        # Ajouter au stock si reçu
        if self.statut == 'recu' and self.quantite_recue > 0:
            self.boisson.quantite_stock += self.quantite_recue
            self.boisson.save()

    @property
    def montant_total(self):
        """Montant total de l'approvisionnement"""
        return self.quantite * self.prix_unitaire

    @property
    def montant_recu(self):
        """Montant de ce qui a été effectivement reçu"""
        return self.quantite_recue * self.prix_unitaire

    def __str__(self):
        return f"{self.numero_appro} - {self.boisson.nom} ({self.quantite})"

    class Meta:
        verbose_name = "Approvisionnement"
        verbose_name_plural = "Approvisionnements"
        ordering = ['-date_commande']


class MouvementStock(models.Model):
    """Historique de tous les mouvements de stock"""
    TYPE_MOUVEMENT_CHOICES = [
        ('entree', 'Entrée'),
        ('sortie', 'Sortie'),
        ('ajustement', 'Ajustement'),
        ('perte', 'Perte/Casse'),
    ]

    boisson = models.ForeignKey(
        Boisson,
        on_delete=models.CASCADE,
        related_name='mouvements'
    )
    type_mouvement = models.CharField(max_length=20, choices=TYPE_MOUVEMENT_CHOICES)
    quantite = models.IntegerField()
    stock_avant = models.IntegerField()
    stock_apres = models.IntegerField()
    
    # Références optionnelles
    vente = models.ForeignKey(
        Vente,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    approvisionnement = models.ForeignKey(
        Approvisionnement,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    
    motif = models.TextField(blank=True)
    date_mouvement = models.DateTimeField(default=timezone.now)
    utilisateur = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"{self.type_mouvement} - {self.boisson.nom} ({self.quantite})"

    class Meta:
        verbose_name = "Mouvement de stock"
        verbose_name_plural = "Mouvements de stock"
        ordering = ['-date_mouvement']


class InventairePhysique(models.Model):
    """Inventaires physiques périodiques"""
    date_inventaire = models.DateTimeField(default=timezone.now)
    responsable = models.CharField(max_length=200)
    statut = models.CharField(
        max_length=20,
        choices=[
            ('en_cours', 'En cours'),
            ('termine', 'Terminé'),
            ('valide', 'Validé'),
        ],
        default='en_cours'
    )
    notes = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Inventaire du {self.date_inventaire.strftime('%d/%m/%Y')}"

    class Meta:
        verbose_name = "Inventaire physique"
        verbose_name_plural = "Inventaires physiques"
        ordering = ['-date_inventaire']


class LigneInventaire(models.Model):
    """Lignes de détail d'un inventaire"""
    inventaire = models.ForeignKey(
        InventairePhysique,
        on_delete=models.CASCADE,
        related_name='lignes'
    )
    boisson = models.ForeignKey(Boisson, on_delete=models.CASCADE)
    stock_theorique = models.IntegerField()
    stock_physique = models.IntegerField()
    
    @property
    def ecart(self):
        """Différence entre stock théorique et physique"""
        return self.stock_physique - self.stock_theorique

    @property
    def valeur_ecart(self):
        """Valeur monétaire de l'écart"""
        return self.ecart * self.boisson.prix_achat

    def __str__(self):
        return f"{self.boisson.nom} - Écart: {self.ecart}"

    class Meta:
        verbose_name = "Ligne d'inventaire"
        verbose_name_plural = "Lignes d'inventaire"
        unique_together = ['inventaire', 'boisson']
        
class Portefeuille(models.Model):
    """Suivi du portefeuille / caisse"""
    TYPE_OPERATION = [
        ('entree', 'Entrée'),
        ('sortie', 'Sortie'),
        ('depot_initial', 'Dépôt initial'),
        ('retrait', 'Retrait'),
    ]
    
    CATEGORIE_OPERATION = [
        ('vente', 'Vente'),
        ('approvisionnement', 'Approvisionnement'),
        ('autre', 'Autre'),
    ]
    
    type_operation = models.CharField(max_length=20, choices=TYPE_OPERATION)
    categorie = models.CharField(max_length=30, choices=CATEGORIE_OPERATION, default='autre')
    montant = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    description = models.TextField(blank=True)
    date_operation = models.DateTimeField(default=timezone.now)
    
    # Liens optionnels
    vente = models.ForeignKey(Vente, on_delete=models.SET_NULL, null=True, blank=True)
    approvisionnement = models.ForeignKey(Approvisionnement, on_delete=models.SET_NULL, null=True, blank=True)
    
    def __str__(self):
        return f"{self.type_operation} - {self.montant} FCFA"
    
    class Meta:
        verbose_name = "Opération Portefeuille"
        verbose_name_plural = "Opérations Portefeuille"
        ordering = ['-date_operation']        