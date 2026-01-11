from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),
    
    # Boissons
    path('boissons/', views.liste_boissons, name='liste_boissons'),
    path('boissons/ajouter/', views.ajouter_boisson, name='ajouter_boisson'),
    path('boissons/<int:pk>/', views.detail_boisson, name='detail_boisson'),
    path('boissons/<int:pk>/modifier/', views.modifier_boisson, name='modifier_boisson'),
    path('boissons/<int:pk>/supprimer/', views.supprimer_boisson, name='supprimer_boisson'),
    path('analyse-rentabilite/', views.analyse_rentabilite, name='analyse_rentabilite'),

    
    # Ventes
    path('ventes/', views.liste_ventes, name='liste_ventes'),
    path('ventes/ajouter/', views.ajouter_vente, name='ajouter_vente'),
    path('ventes/<int:pk>/', views.detail_vente, name='detail_vente'),
    
    # Approvisionnements
    path('approvisionnements/', views.liste_approvisionnements, name='liste_approvisionnements'),
    path('approvisionnements/ajouter/', views.ajouter_approvisionnement, name='ajouter_approvisionnement'),
    path('approvisionnements/<int:pk>/recevoir/', views.recevoir_approvisionnement, name='recevoir_approvisionnement'),
    
    # Clients
    path('clients/', views.liste_clients, name='liste_clients'),
    path('clients/ajouter/', views.ajouter_client, name='ajouter_client'),
    
    # Catégories
    path('categories/', views.liste_categories, name='liste_categories'),
    path('categories/ajouter/', views.ajouter_categorie, name='ajouter_categorie'),

    # Rentabilité (NOUVEAU)
    path('rentabilite/', views.analyse_rentabilite, name='rentabilite'),
    
    # Rapports
    path('rapports/', views.rapports, name='rapports'),
]