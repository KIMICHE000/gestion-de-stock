from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from decimal import Decimal 
from .models import Categorie, Boisson, Client, Vente, Approvisionnement, Portefeuille


def dashboard(request):
    """Tableau de bord"""
    boissons = Boisson.objects.filter(actif=True)
    ventes = Vente.objects.all().order_by('-date_vente')[:10]
    boissons_stock_bas = Boisson.objects.filter(quantite_stock__lte=5, actif=True)
    
    context = {
        'total_boissons': boissons.count(),
        'boissons_stock_bas': boissons_stock_bas,
        'dernieres_ventes': ventes,
    }
    return render(request, 'gestion_stock/dashboard.html', context)


def liste_boissons(request):
    """Liste des boissons"""
    boissons = Boisson.objects.filter(actif=True)
    categories = Categorie.objects.all()
    return render(request, 'gestion_stock/liste_boissons.html', {
        'boissons': boissons,
        'categories': categories
    })


def detail_boisson(request, pk):
    """Détail d'une boisson"""
    boisson = get_object_or_404(Boisson, pk=pk)
    return render(request, 'gestion_stock/detail_boisson.html', {'boisson': boisson})


def ajouter_boisson(request):
    """Ajouter une boisson"""
    if request.method == 'POST':
        try:
            Boisson.objects.create(
                nom=request.POST.get('nom'),
                categorie_id=request.POST.get('categorie') or None,
                marque=request.POST.get('marque', ''),
                prix_achat=Decimal(request.POST.get('prix_achat', 0)),
                prix_vente=Decimal(request.POST.get('prix_vente', 0)),
                quantite_stock=int(request.POST.get('quantite_stock', 0)),
                stock_minimum=int(request.POST.get('stock_minimum', 5)),
                volume=request.POST.get('volume', ''),
                actif=True
            )
            messages.success(request, '✅ Boisson ajoutée avec succès!')
            return redirect('liste_boissons')
        except Exception as e:
            messages.error(request, f'❌ Erreur lors de l\'ajout: {str(e)}')
    
    categories = Categorie.objects.all()
    return render(request, 'gestion_stock/form_boisson.html', {
        'categories': categories,
        'titre': 'Ajouter une boisson'
    })


def modifier_boisson(request, pk):
    """Modifier une boisson"""
    boisson = get_object_or_404(Boisson, pk=pk)
    
    if request.method == 'POST':
        try:
            boisson.nom = request.POST.get('nom')
            boisson.categorie_id = request.POST.get('categorie') or None
            boisson.marque = request.POST.get('marque', '')
            boisson.prix_achat = Decimal(request.POST.get('prix_achat', 0))
            boisson.prix_vente = Decimal(request.POST.get('prix_vente', 0))
            boisson.quantite_stock = int(request.POST.get('quantite_stock', 0))
            boisson.stock_minimum = int(request.POST.get('stock_minimum', 5))
            boisson.volume = request.POST.get('volume', '')
            boisson.save()
            messages.success(request, '✅ Boisson modifiée avec succès!')
            return redirect('detail_boisson', pk=pk)
        except Exception as e:
            messages.error(request, f'❌ Erreur lors de la modification: {str(e)}')
    
    categories = Categorie.objects.all()
    return render(request, 'gestion_stock/form_boisson.html', {
        'boisson': boisson,
        'categories': categories,
        'titre': 'Modifier'
    })


def supprimer_boisson(request, pk):
    """Désactiver une boisson"""
    boisson = get_object_or_404(Boisson, pk=pk)
    boisson.actif = False
    boisson.save()
    messages.success(request, '🗑️ Boisson désactivée')
    return redirect('liste_boissons')

def analyse_rentabilite(request):
    """Analyse de rentabilité globale avec portefeuille"""
    
    # Gestion du portefeuille
    if request.method == 'POST':
        try:
            Portefeuille.objects.create(
                type_operation=request.POST.get('type_operation'),
                categorie=request.POST.get('categorie', 'autre'),
                montant=Decimal(request.POST.get('montant', 0)),
                description=request.POST.get('description', '')
            )
            messages.success(request, '✅ Opération enregistrée!')
            return redirect('rentabilite')
        except Exception as e:
            messages.error(request, f'❌ Erreur: {str(e)}')
    
    boissons = Boisson.objects.filter(actif=True)
    ventes = Vente.objects.filter(statut='payee')
    
    # Calcul du portefeuille
    operations = Portefeuille.objects.all()
    solde_portefeuille = Decimal('0')
    for op in operations:
        if op.type_operation in ['entree', 'depot_initial']:
            solde_portefeuille += op.montant
        else:
            solde_portefeuille -= op.montant
    
    # Calculs sur le STOCK ACTUEL (potentiel)
    capital_total = sum(b.capital_investi() for b in boissons)
    ca_potentiel_total = sum(b.chiffre_affaires_potentiel() for b in boissons)
    benefice_potentiel = ca_potentiel_total - capital_total
    
    # Calculs sur les VENTES RÉALISÉES
    benefice_realise = sum(v.benefice for v in ventes)
    ca_realise = sum(v.montant_total for v in ventes)
    cout_ventes = sum(v.quantite * v.boisson.prix_achat for v in ventes)
    
    # Statistiques
    boissons_rentables = [b for b in boissons if b.est_rentable()]
    boissons_deficit = [b for b in boissons if not b.est_rentable() and b.prix_vente < b.prix_achat]
    
    context = {
        'boissons': boissons,
        
        # Portefeuille
        'solde_portefeuille': solde_portefeuille,
        'operations_recentes': operations[:10],
        
        # STOCK ACTUEL (potentiel)
        'capital_total': capital_total,
        'ca_potentiel_total': ca_potentiel_total,
        'benefice_potentiel': benefice_potentiel,
        
        # VENTES RÉALISÉES (historique)
        'benefice_realise': benefice_realise,
        'ca_realise': ca_realise,
        'cout_ventes': cout_ventes,
        'nombre_ventes': ventes.count(),
        
        # Statistiques
        'nombre_rentables': len(boissons_rentables),
        'nombre_deficit': len(boissons_deficit),
        'pourcentage_rentable': (len(boissons_rentables) / len(boissons) * 100) if boissons else 0,
    }
    return render(request, 'gestion_stock/analyse_rentabilite.html', context)

def liste_ventes(request):
    """Liste des ventes"""
    ventes = Vente.objects.all().order_by('-date_vente')[:50]
    return render(request, 'gestion_stock/liste_ventes.html', {'ventes': ventes})


def ajouter_vente(request):
    """Nouvelle vente"""
    if request.method == 'POST':
        try:
            boisson = Boisson.objects.get(pk=request.POST.get('boisson'))
            quantite = int(request.POST.get('quantite'))
            
            # Vérifier le stock
            if boisson.quantite_stock < quantite:
                messages.error(request, '❌ Stock insuffisant!')
                return redirect('ajouter_vente')
            
            # Créer la vente
            vente = Vente.objects.create(
                boisson=boisson,
                client_id=request.POST.get('client') or None,
                quantite=quantite,
                prix_unitaire=Decimal(request.POST.get('prix_unitaire', boisson.prix_vente)),
                remise=Decimal(request.POST.get('remise', 0)),
                statut='payee',
                moyen_paiement=request.POST.get('moyen_paiement', 'especes')
            )
            
            # Déduire du stock
            boisson.quantite_stock -= quantite
            boisson.save()
            
            messages.success(request, f'✅ Vente enregistrée! Numéro: {vente.numero_vente}')
            return redirect('liste_ventes')
        except Exception as e:
            messages.error(request, f'❌ Erreur: {str(e)}')
    
    boissons = Boisson.objects.filter(actif=True, quantite_stock__gt=0)
    clients = Client.objects.all()
    return render(request, 'gestion_stock/form_vente.html', {
        'boissons': boissons,
        'clients': clients
    })


def detail_vente(request, pk):
    """Détail d'une vente"""
    vente = get_object_or_404(Vente, pk=pk)
    return render(request, 'gestion_stock/detail_vente.html', {'vente': vente})


def liste_approvisionnements(request):
    """Liste des approvisionnements"""
    appros = Approvisionnement.objects.all().order_by('-date_commande')[:50]
    return render(request, 'gestion_stock/liste_approvisionnements.html', {
        'approvisionnements': appros
    })


def ajouter_approvisionnement(request):
    """Nouvel approvisionnement"""
    if request.method == 'POST':
        try:
            boisson = Boisson.objects.get(pk=request.POST.get('boisson'))
            quantite = int(request.POST.get('quantite'))
            statut = request.POST.get('statut', 'en_attente')
            
            appro = Approvisionnement.objects.create(
                boisson=boisson,
                fournisseur=request.POST.get('fournisseur', ''),
                quantite=quantite,
                prix_unitaire=Decimal(request.POST.get('prix_unitaire', 0)),
                statut=statut,
                numero_facture=request.POST.get('numero_facture', '')
            )
            
            # Si statut = reçu, ajouter au stock
            if statut == 'recu':
                appro.quantite_recue = quantite
                boisson.quantite_stock += quantite
                boisson.save()
                appro.save()
            
            messages.success(request, f'✅ Approvisionnement enregistré! Numéro: {appro.numero_appro}')
            return redirect('liste_approvisionnements')
        except Exception as e:
            messages.error(request, f'❌ Erreur: {str(e)}')
    
    boissons = Boisson.objects.filter(actif=True)
    return render(request, 'gestion_stock/form_approvisionnement.html', {
        'boissons': boissons
    })


def recevoir_approvisionnement(request, pk):
    """Recevoir un approvisionnement"""
    appro = get_object_or_404(Approvisionnement, pk=pk)
    
    if appro.statut == 'en_attente':
        appro.statut = 'recu'
        appro.quantite_recue = appro.quantite
        appro.boisson.quantite_stock += appro.quantite
        appro.boisson.save()
        appro.save()
        messages.success(request, '✅ Approvisionnement reçu!')
    
    return redirect('liste_approvisionnements')


def liste_clients(request):
    """Liste des clients"""
    clients = Client.objects.all().order_by('nom')
    return render(request, 'gestion_stock/liste_clients.html', {'clients': clients})


def ajouter_client(request):
    """Ajouter un client"""
    if request.method == 'POST':
        try:
            Client.objects.create(
                nom=request.POST.get('nom'),
                telephone=request.POST.get('telephone', ''),
                email=request.POST.get('email', ''),
                adresse=request.POST.get('adresse', ''),
                type_client=request.POST.get('type_client', 'particulier'),
                notes=request.POST.get('notes', '')
            )
            messages.success(request, '✅ Client ajouté avec succès!')
            return redirect('liste_clients')
        except Exception as e:
            messages.error(request, f'❌ Erreur: {str(e)}')
    
    return render(request, 'gestion_stock/form_client.html')


def liste_categories(request):
    """Liste des catégories"""
    categories = Categorie.objects.all().order_by('nom')
    return render(request, 'gestion_stock/liste_categories.html', {
        'categories': categories
    })


def ajouter_categorie(request):
    """Ajouter une catégorie"""
    if request.method == 'POST':
        try:
            Categorie.objects.create(
                nom=request.POST.get('nom'),
                description=request.POST.get('description', '')
            )
            messages.success(request, '✅ Catégorie ajoutée avec succès!')
            return redirect('liste_categories')
        except Exception as e:
            messages.error(request, f'❌ Erreur: {str(e)}')
    
    return render(request, 'gestion_stock/form_categorie.html')


def rapports(request):
    """Rapports"""
    return render(request, 'gestion_stock/rapports.html')