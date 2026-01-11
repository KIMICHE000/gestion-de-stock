from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Sum, Count
from .models import (
    Categorie, Boisson, Client, Vente, 
    Approvisionnement, MouvementStock, 
    InventairePhysique, LigneInventaire
)


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ['nom', 'nombre_boissons', 'description', 'date_creation']
    search_fields = ['nom', 'description']
    list_per_page = 20
    
    def nombre_boissons(self, obj):
        return obj.boissons.count()
    nombre_boissons.short_description = "Nombre de boissons"


@admin.register(Boisson)
class BoissonAdmin(admin.ModelAdmin):
    list_display = [
        'nom', 'categorie', 'volume', 'prix_achat', 'prix_vente', 
        'stock_status', 'quantite_stock', 'benefice_unitaire', 'actif'
    ]
    list_filter = ['categorie', 'actif', 'unite_mesure']
    search_fields = ['nom', 'marque', 'code_barre', 'description']
    list_editable = ['prix_vente', 'quantite_stock', 'actif']
    readonly_fields = ['date_ajout', 'date_modification', 'valeur_stock_display']
    list_per_page = 25
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('nom', 'categorie', 'marque', 'code_barre', 'description', 'image')
        }),
        ('Prix', {
            'fields': ('prix_achat', 'prix_vente', 'valeur_stock_display'),
            'classes': ('wide',)
        }),
        ('Stock', {
            'fields': ('quantite_stock', 'stock_minimum', 'stock_maximum', 'unite_mesure', 'volume'),
            'classes': ('wide',)
        }),
        ('Statut', {
            'fields': ('actif', 'date_ajout', 'date_modification')
        }),
    )
    
    def stock_status(self, obj):
        """Affiche le statut du stock avec des couleurs"""
        if obj.stock_critique:
            color = 'red'
            icon = '🔴'
            text = 'CRITIQUE'
        elif obj.en_rupture:
            color = 'orange'
            icon = '⚠️'
            text = 'BAS'
        elif obj.quantite_stock > obj.stock_maximum:
            color = 'blue'
            icon = '📦'
            text = 'SURPLUS'
        else:
            color = 'green'
            icon = '✅'
            text = 'OK'
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{} {}</span>',
            color, icon, text
        )
    stock_status.short_description = "Statut"
    
    def valeur_stock_display(self, obj):
        """Affiche la valeur du stock"""
        return f"{obj.valeur_stock:,.0f} FCFA"
    valeur_stock_display.short_description = "Valeur du stock"
    
    actions = ['marquer_actif', 'marquer_inactif', 'alerter_stock_bas']
    
    def marquer_actif(self, request, queryset):
        updated = queryset.update(actif=True)
        self.message_user(request, f"{updated} boisson(s) marquée(s) comme active(s).")
    marquer_actif.short_description = "Marquer comme actif"
    
    def marquer_inactif(self, request, queryset):
        updated = queryset.update(actif=False)
        self.message_user(request, f"{updated} boisson(s) marquée(s) comme inactive(s).")
    marquer_inactif.short_description = "Marquer comme inactif"
    
    def alerter_stock_bas(self, request, queryset):
        boissons_bas = [b for b in queryset if b.en_rupture]
        if boissons_bas:
            noms = ", ".join([b.nom for b in boissons_bas])
            self.message_user(
                request, 
                f"⚠️ {len(boissons_bas)} boisson(s) en stock bas: {noms}",
                level='warning'
            )
        else:
            self.message_user(request, "✅ Aucune boisson en stock bas dans la sélection.")
    alerter_stock_bas.short_description = "Vérifier stock bas"


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['nom', 'type_client', 'telephone', 'email', 'total_achats', 'date_creation']
    list_filter = ['type_client', 'date_creation']
    search_fields = ['nom', 'telephone', 'email']
    readonly_fields = ['date_creation']
    list_per_page = 25
    
    fieldsets = (
        ('Informations personnelles', {
            'fields': ('nom', 'telephone', 'email', 'type_client')
        }),
        ('Adresse', {
            'fields': ('adresse',)
        }),
        ('Informations supplémentaires', {
            'fields': ('notes', 'date_creation'),
            'classes': ('collapse',)
        }),
    )
    
    def total_achats(self, obj):
        """Nombre total d'achats du client"""
        return obj.achats.filter(statut='payee').count()
    total_achats.short_description = "Nb achats"


class VenteAdmin(admin.ModelAdmin):
    list_display = [
        'numero_vente', 'date_vente', 'boisson', 'client', 
        'quantite', 'montant_total_display', 'statut_badge', 'moyen_paiement'
    ]
    list_filter = ['statut', 'moyen_paiement', 'date_vente']
    search_fields = ['numero_vente', 'boisson__nom', 'client__nom']
    readonly_fields = [
        'numero_vente', 'montant_brut', 'montant_remise', 
        'montant_total', 'benefice', 'date_creation'
    ]
    date_hierarchy = 'date_vente'
    list_per_page = 25
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('numero_vente', 'boisson', 'client', 'date_vente')
        }),
        ('Détails de la vente', {
            'fields': ('quantite', 'prix_unitaire', 'remise'),
            'classes': ('wide',)
        }),
        ('Montants', {
            'fields': ('montant_brut', 'montant_remise', 'montant_total', 'benefice'),
            'classes': ('collapse',)
        }),
        ('Paiement', {
            'fields': ('statut', 'moyen_paiement')
        }),
        ('Informations supplémentaires', {
            'fields': ('notes', 'date_creation'),
            'classes': ('collapse',)
        }),
    )
    
    def montant_total_display(self, obj):
        return f"{obj.montant_total:,.0f} FCFA"
    montant_total_display.short_description = "Montant"
    montant_total_display.admin_order_field = 'prix_unitaire'
    
    def statut_badge(self, obj):
        """Affiche le statut avec des couleurs"""
        colors = {
            'payee': 'green',
            'en_attente': 'orange',
            'annulee': 'red'
        }
        labels = {
            'payee': '✅ Payée',
            'en_attente': '⏳ En attente',
            'annulee': '❌ Annulée'
        }
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            colors.get(obj.statut, 'black'),
            labels.get(obj.statut, obj.statut)
        )
    statut_badge.short_description = "Statut"
    
    actions = ['marquer_payee', 'annuler_vente']
    
    def marquer_payee(self, request, queryset):
        updated = queryset.filter(statut='en_attente').update(statut='payee')
        self.message_user(request, f"{updated} vente(s) marquée(s) comme payée(s).")
    marquer_payee.short_description = "Marquer comme payée"
    
    def annuler_vente(self, request, queryset):
        updated = queryset.exclude(statut='annulee').update(statut='annulee')
        self.message_user(request, f"{updated} vente(s) annulée(s).")
    annuler_vente.short_description = "Annuler la vente"

admin.site.register(Vente, VenteAdmin)


@admin.register(Approvisionnement)
class ApprovisionnementAdmin(admin.ModelAdmin):
    list_display = [
        'numero_appro', 'date_commande', 'boisson', 'fournisseur',
        'quantite', 'quantite_recue', 'montant_total_display', 'statut_badge'
    ]
    list_filter = ['statut', 'date_commande', 'date_reception']
    search_fields = ['numero_appro', 'boisson__nom', 'fournisseur', 'numero_facture']
    readonly_fields = [
        'numero_appro', 'montant_total', 'montant_recu', 'date_creation'
    ]
    date_hierarchy = 'date_commande'
    list_per_page = 25
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('numero_appro', 'boisson', 'fournisseur', 'numero_facture')
        }),
        ('Quantités', {
            'fields': ('quantite', 'quantite_recue', 'prix_unitaire'),
            'classes': ('wide',)
        }),
        ('Montants', {
            'fields': ('montant_total', 'montant_recu'),
            'classes': ('collapse',)
        }),
        ('Dates et statut', {
            'fields': ('date_commande', 'date_reception', 'statut')
        }),
        ('Informations supplémentaires', {
            'fields': ('notes', 'date_creation'),
            'classes': ('collapse',)
        }),
    )
    
    def montant_total_display(self, obj):
        return f"{obj.montant_total:,.0f} FCFA"
    montant_total_display.short_description = "Montant"
    
    def statut_badge(self, obj):
        """Affiche le statut avec des couleurs"""
        colors = {
            'recu': 'green',
            'en_attente': 'orange',
            'partiel': 'blue',
            'annule': 'red'
        }
        labels = {
            'recu': '✅ Reçu',
            'en_attente': '⏳ En attente',
            'partiel': '📦 Partiel',
            'annule': '❌ Annulé'
        }
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            colors.get(obj.statut, 'black'),
            labels.get(obj.statut, obj.statut)
        )
    statut_badge.short_description = "Statut"
    
    actions = ['marquer_recu', 'annuler_approvisionnement']
    
    def marquer_recu(self, request, queryset):
        for appro in queryset.filter(statut='en_attente'):
            appro.quantite_recue = appro.quantite
            appro.statut = 'recu'
            appro.save()
        self.message_user(request, f"{queryset.count()} approvisionnement(s) marqué(s) comme reçu(s).")
    marquer_recu.short_description = "Marquer comme reçu"
    
    def annuler_approvisionnement(self, request, queryset):
        updated = queryset.exclude(statut='annule').update(statut='annule')
        self.message_user(request, f"{updated} approvisionnement(s) annulé(s).")
    annuler_approvisionnement.short_description = "Annuler"


@admin.register(MouvementStock)
class MouvementStockAdmin(admin.ModelAdmin):
    list_display = [
        'date_mouvement', 'boisson', 'type_mouvement_badge', 
        'quantite', 'stock_avant', 'stock_apres', 'utilisateur'
    ]
    list_filter = ['type_mouvement', 'date_mouvement', 'boisson']
    search_fields = ['boisson__nom', 'motif', 'utilisateur']
    readonly_fields = [
        'boisson', 'type_mouvement', 'quantite', 'stock_avant', 
        'stock_apres', 'date_mouvement', 'vente', 'approvisionnement'
    ]
    date_hierarchy = 'date_mouvement'
    list_per_page = 50
    
    def type_mouvement_badge(self, obj):
        """Affiche le type de mouvement avec des couleurs"""
        colors = {
            'entree': 'green',
            'sortie': 'red',
            'ajustement': 'blue',
            'perte': 'orange'
        }
        icons = {
            'entree': '⬆️',
            'sortie': '⬇️',
            'ajustement': '🔄',
            'perte': '⚠️'
        }
        return format_html(
            '<span style="color: {}; font-weight: bold;">{} {}</span>',
            colors.get(obj.type_mouvement, 'black'),
            icons.get(obj.type_mouvement, ''),
            obj.get_type_mouvement_display()
        )
    type_mouvement_badge.short_description = "Type"
    
    def has_add_permission(self, request):
        # Empêcher l'ajout manuel de mouvements
        return False
    
    def has_delete_permission(self, request, obj=None):
        # Empêcher la suppression de mouvements
        return False


class LigneInventaireInline(admin.TabularInline):
    model = LigneInventaire
    extra = 0
    fields = ['boisson', 'stock_theorique', 'stock_physique', 'ecart_display', 'valeur_ecart_display']
    readonly_fields = ['ecart_display', 'valeur_ecart_display']
    
    def ecart_display(self, obj):
        ecart = obj.ecart
        color = 'green' if ecart >= 0 else 'red'
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color, ecart
        )
    ecart_display.short_description = "Écart"
    
    def valeur_ecart_display(self, obj):
        valeur = obj.valeur_ecart
        color = 'green' if valeur >= 0 else 'red'
        return format_html(
            '<span style="color: {};">{:,.0f} FCFA</span>',
            color, valeur
        )
    valeur_ecart_display.short_description = "Valeur écart"


@admin.register(InventairePhysique)
class InventairePhysiqueAdmin(admin.ModelAdmin):
    list_display = ['date_inventaire', 'responsable', 'statut_badge', 'nombre_lignes', 'ecart_total']
    list_filter = ['statut', 'date_inventaire']
    search_fields = ['responsable', 'notes']
    readonly_fields = ['date_creation', 'ecart_total', 'valeur_ecart_total']
    date_hierarchy = 'date_inventaire'
    inlines = [LigneInventaireInline]
    list_per_page = 20
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('date_inventaire', 'responsable', 'statut')
        }),
        ('Résumé', {
            'fields': ('ecart_total', 'valeur_ecart_total'),
            'classes': ('collapse',)
        }),
        ('Notes', {
            'fields': ('notes', 'date_creation'),
            'classes': ('collapse',)
        }),
    )
    
    def statut_badge(self, obj):
        colors = {
            'en_cours': 'orange',
            'termine': 'blue',
            'valide': 'green'
        }
        labels = {
            'en_cours': '⏳ En cours',
            'termine': '✅ Terminé',
            'valide': '✔️ Validé'
        }
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            colors.get(obj.statut, 'black'),
            labels.get(obj.statut, obj.statut)
        )
    statut_badge.short_description = "Statut"
    
    def nombre_lignes(self, obj):
        return obj.lignes.count()
    nombre_lignes.short_description = "Nb lignes"
    
    def ecart_total(self, obj):
        total = sum([ligne.ecart for ligne in obj.lignes.all()])
        color = 'green' if total >= 0 else 'red'
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color, total
        )
    ecart_total.short_description = "Écart total"
    
    def valeur_ecart_total(self, obj):
        total = sum([ligne.valeur_ecart for ligne in obj.lignes.all()])
        color = 'green' if total >= 0 else 'red'
        return format_html(
            '<span style="color: {};">{:,.0f} FCFA</span>',
            color, total
        )
    valeur_ecart_total.short_description = "Valeur écart total"


# Configuration du site d'administration
admin.site.site_header = "🥤 Gestion Stock Boissons"
admin.site.site_title = "Gestion Stock"
admin.site.index_title = "Tableau de bord"