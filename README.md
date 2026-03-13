# Devoir Django - Gestion de Tâches Collaboratives ESMT

**Auteur : Souleymane Barry**  
**Classe : LTI3DAR**

Ce projet est une application Django complète pour la gestion collaborative de projets et de tâches à l'ESMT. Il permet aux étudiants et professeurs de créer des projets, assigner des tâches, suivre les progrès et calculer des primes basées sur les performances.

---

## 🧰 Tech Stack

- **Python 3.8+**
- **Django 4.2** (framework web)
- **Django REST Framework (DRF)** (API REST)
- **Simple JWT** (authentification JWT)
- **DRF-YASG** (documentation Swagger/OpenAPI)
- **Django CORS Headers** (gestion CORS)
- **Django Filter** (filtrage API)
- **SQLite** (base de données par défaut)
- **python-dotenv** (variables d'environnement)

---

## 🚀 Installation & Démarrage

### 1. Créer la structure de dossiers

```bash
mkdir -p backend/apps/{accounts,projects,tasks}
mkdir -p backend/templates/{accounts,projects,tasks}
mkdir -p backend/static/{css,js,images}
mkdir -p backend/media/avatars
```

### 2. Créer l'environnement virtuel

```bash
cd backend
python -m venv venv
# Sur Windows :
venv\Scripts\activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Initialiser le projet Django

```bash
django-admin startproject config .
```

### 5. Créer les applications Django

```bash
python manage.py startapp accounts apps/accounts
python manage.py startapp projects apps/projects
python manage.py startapp tasks apps/tasks
```

### 6. Migrations initiales

```bash
python manage.py makemigrations
python manage.py migrate
```

### 7. Création du superutilisateur

```bash
python manage.py createsuperuser
```

**Identifiants par défaut suggérés :** `admin` / `admin123`

### 8. Lancer le serveur

```bash
python manage.py runserver
```

Ouvrir le navigateur sur : http://127.0.0.1:8000/

---

## 🏗️ Structure du Projet

```
backend/
├── config/                    # Configuration Django
│   ├── settings.py           # Paramètres principaux
│   ├── urls.py              # Routes principales
│   ├── wsgi.py
│   └── asgi.py
├── apps/
│   ├── accounts/             # Gestion utilisateurs
│   │   ├── models.py        # Modèle User personnalisé
│   │   ├── views.py         # Vues API + templates
│   │   ├── serializers.py   # Sérialiseurs DRF
│   │   └── urls.py          # Routes comptes
│   ├── projects/            # Gestion projets
│   │   ├── models.py        # Modèle Projet
│   │   ├── views.py         # ViewSet projets
│   │   └── permissions.py   # Permissions personnalisées
│   └── tasks/               # Gestion tâches
│       ├── models.py        # Modèles Tache + Statistiques
│       ├── views.py         # ViewSet tâches
│       ├── views_stats.py   # Vues statistiques
│       └── urls_prime.py    # Routes primes
├── templates/               # Templates HTML
│   ├── accounts/            # Pages connexion/profil
│   ├── projects/            # Pages projets
│   └── tasks/               # Pages tâches
├── static/                  # Fichiers statiques
│   ├── css/
│   ├── js/
│   └── images/
├── media/                   # Fichiers uploadés
│   └── avatars/             # Photos de profil
├── requirements.txt         # Dépendances Python
├── manage.py               # Script Django
└── db.sqlite3              # Base de données
```

---

## 📊 Modèles de Données

### 1. Modèle User (Gestion des utilisateurs)

Représente tous les utilisateurs (étudiants/professeurs).

```python
class User(AbstractUser):
    class Types(models.TextChoices):
        ETUDIANT = 'ETUDIANT', 'Étudiant'
        PROFESSEUR = 'PROFESSEUR', 'Professeur'

    type_utilisateur = models.CharField(
        max_length=20,
        choices=Types.choices,
        default=Types.ETUDIANT
    )
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    bio = models.TextField(max_length=500, blank=True)
    telephone = models.CharField(max_length=20, blank=True)
```

**Champs principaux :**
- `type_utilisateur` : Distingue étudiant/professeur
- `avatar` : Photo de profil
- `bio` : Biographie
- `telephone` : Contact

**Propriétés utiles :**
```python
@property
def est_etudiant(self):
    return self.type_utilisateur == 'ETUDIANT'

@property
def est_professeur(self):
    return self.type_utilisateur == 'PROFESSEUR'
```

### 2. Modèle Projet

Gère les projets collaboratifs.

```python
class Projet(models.Model):
    titre = models.CharField(max_length=200)
    description = models.TextField()
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='projets_crees'
    )
    membres = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='projets'
    )
    date_creation = models.DateTimeField(auto_now_add=True)
```

**Relations :**
- `cree_par` : Un projet = un créateur
- `membres` : Plusieurs membres par projet
- `taches` : Relation inverse vers les tâches

**Méthode de calcul :**
```python
def progression(self):
    """Calcule le % d'avancement"""
    total = self.taches.count()
    if total == 0:
        return 0
    terminees = self.taches.filter(statut='TERMINE').count()
    return int((terminees / total) * 100)
```

### 3. Modèle Tache

Représente les tâches individuelles.

```python
class Tache(models.Model):
    class Statut(models.TextChoices):
        A_FAIRE = 'A_FAIRE', 'À faire'
        EN_COURS = 'EN_COURS', 'En cours'
        TERMINE = 'TERMINE', 'Terminé'

    titre = models.CharField(max_length=200)
    description = models.TextField()
    projet = models.ForeignKey(Projet, on_delete=models.CASCADE, related_name='taches')
    assignee_a = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='taches_assignees'
    )
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='taches_creees'
    )
    statut = models.CharField(max_length=20, choices=Statut.choices, default='A_FAIRE')
    date_limite = models.DateTimeField()
    date_fin = models.DateTimeField(null=True, blank=True)
```

**Méthodes intelligentes :**
```python
def save(self, *args, **kwargs):
    """Gère automatiquement la date de fin"""
    if self.statut == 'TERMINE' and not self.date_fin:
        self.date_fin = timezone.now()
    super().save(*args, **kwargs)

def est_terminee_dans_les_delais(self):
    """Vérifie si finie à temps"""
    if self.date_fin and self.date_limite:
        return self.date_fin <= self.date_limite
    return False

@property
def est_en_retard(self):
    """Indique si en retard"""
    if self.statut != 'TERMINE':
        return timezone.now() > self.date_limite
    return False
```

### 4. Classe StatistiquesTaches

Calcule les performances et primes.

```python
class StatistiquesTaches:
    @staticmethod
    def get_statistiques_utilisateur(utilisateur, periode='annee'):
        """Stats pour un utilisateur"""
        maintenant = timezone.now()
        
        if periode == 'trimestre':
            date_debut = maintenant - timedelta(days=90)
        else:
            date_debut = maintenant - timedelta(days=365)
        
        taches = Tache.objects.filter(
            assignee_a=utilisateur,
            date_creation__gte=date_debut
        )
        
        total = taches.count()
        terminees = taches.filter(statut='TERMINE').count()
        
        dans_delais = sum(
            1 for t in taches.filter(statut='TERMINE')
            if t.est_terminee_dans_les_delais()
        )
        
        return {
            'total_taches': total,
            'taches_terminees': terminees,
            'taux_achevement': (terminees / total * 100) if total > 0 else 0,
            'taux_delais': (dans_delais / terminees * 100) if terminees > 0 else 0
        }
```

**Système de primes :**
```python
@staticmethod
def calculer_prime(utilisateur):
    """30 000 FCFA pour 90%, 100 000 FCFA pour 100%"""
    if not utilisateur.est_professeur:
        return 0
    
    stats = StatistiquesTaches.get_statistiques_utilisateur(utilisateur)
    taux = stats['taux_delais']  # Taux de respect des délais
    
    if taux >= 100:
        return 100000  # Prime de 100 000 FCFA
    elif taux >= 90:
        return 30000   # Prime de 30 000 FCFA
    return 0
```

---

## 🔌 Routes API Disponibles

### Authentification
| Méthode | URL | Description |
|---------|-----|-------------|
| POST | `/api/token/` | Obtenir token JWT |
| POST | `/api/token/refresh/` | Rafraîchir token |
| POST | `/api/inscription/` | Inscription |
| GET | `/api/profil/` | Consulter profil |
| PUT | `/api/profil/` | Modifier profil |

### Projets
| Méthode | URL | Description |
|---------|-----|-------------|
| GET | `/api/projets/` | Lister projets |
| POST | `/api/projets/` | Créer projet |
| GET | `/api/projets/{id}/` | Détail projet |
| PUT | `/api/projets/{id}/` | Modifier projet |
| DELETE | `/api/projets/{id}/` | Supprimer projet |
| POST | `/api/projets/{id}/ajouter_membre/` | Ajouter membre |
| DELETE | `/api/projets/{id}/retirer_membre/` | Retirer membre |

### Tâches
| Méthode | URL | Description |
|---------|-----|-------------|
| GET | `/api/taches/` | Lister tâches |
| POST | `/api/taches/` | Créer tâche |
| GET | `/api/taches/{id}/` | Détail tâche |
| PUT | `/api/taches/{id}/` | Modifier tâche |
| DELETE | `/api/taches/{id}/` | Supprimer tâche |
| POST | `/api/taches/{id}/changer_statut/` | Changer statut |
| GET | `/api/taches/mes_taches/` | Mes tâches |

### Statistiques & Primes
| Méthode | URL | Description |
|---------|-----|-------------|
| GET | `/api/stats/utilisateur/` | Mes statistiques |
| GET | `/api/stats/utilisateur/{id}/` | Stats d'un utilisateur |
| GET | `/api/stats/primes/` | Liste des primes |

---

## 📋 Fonctionnalités Clés

- ✅ **Authentification JWT** sécurisée
- ✅ **Gestion collaborative** de projets
- ✅ **Assignation de tâches** avec suivi de statut
- ✅ **Calcul automatique** de primes pour professeurs
- ✅ **Interface Web** basique (templates Django)
- ✅ **API REST complète** avec documentation Swagger
- ✅ **Gestion des médias** (avatars, etc.)
- ✅ **Permissions personnalisées** (créateur vs membres)
- ✅ **Statistiques détaillées** (achèvement, délais)

---

## 📝 Notes Importantes

- **Base de données :** SQLite (`db.sqlite3`) - facile pour développement
- **Variables d'environnement :** Utiliser `.env` pour `SECRET_KEY`, `DEBUG`, etc.
- **Documentation API :** Accessible via `/swagger/` ou `/redoc/`
- **Superutilisateur :** Créer avec `python manage.py createsuperuser`
- **Primes :** Calculées sur le taux de respect des délais (90% = 30k FCFA, 100% = 100k FCFA)
-  le frontend avec Django Templates 

---

## 🎯 Cahier des Charges Respecté

- ✅ Modèle User personnalisé (Étudiant/Professeur)
- ✅ Gestion de projets avec membres
- ✅ Tâches avec statuts et délais
- ✅ Calcul de primes automatique
- ✅ API REST + interface Web
- ✅ Authentification sécurisée
- ✅ Documentation complète

---

*Installation terminée !*  
*Lancez le serveur avec : `python manage.py runserver`*
