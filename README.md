# 🚀 API Scraping d'Offres d'Emploi - Bénin

API Flask moderne pour scraper, stocker et gérer des offres d'emploi depuis plusieurs sites béninois.

## ✨ Fonctionnalités

- ✅ **Scraping multi-sites** avec architecture modulaire
- ✅ **Détection automatique des doublons** via hash MD5
- ✅ **Stockage MySQL** avec gestion de l'historique
- ✅ **Cache intelligent** pour performances optimales
- ✅ **API RESTful** complète
- ✅ **Recherche et filtres** avancés
- ✅ **Statistiques** détaillées

## 📦 Installation

### 1. Prérequis
```bash
- Python 3.8+
- MySQL 5.7+ ou MariaDB 10.3+
```

### 2. Cloner et installer
```bash
git clone <votre-repo>
cd job-scraper-api
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configuration Base de Données

**Créer la base de données MySQL:**
```sql
CREATE DATABASE job_scraper_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'job_user'@'localhost' IDENTIFIED BY 'votre_password';
GRANT ALL PRIVILEGES ON job_scraper_db.* TO 'job_user'@'localhost';
FLUSH PRIVILEGES;
```

**Configurer `.env`:**
```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=job_user
DB_PASSWORD=votre_password
DB_NAME=job_scraper_db

FLASK_ENV=development
SECRET_KEY=votre_secret_key_super_secure
CACHE_DURATION_MINUTES=30
```

### 4. Initialiser la base de données
```bash
# Créer les tables
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

Ou simplement lancer l'app (les tables seront créées automatiquement):
```bash
python run.py
```

## 🎯 Utilisation

### Démarrer l'API
```bash
python run.py
```

L'API sera disponible sur `http://localhost:5000`

### Endpoints Principaux

#### 📋 Récupérer toutes les offres
```bash
GET /api/jobs
```

#### 🔍 Rechercher
```bash
GET /api/jobs/search?q=développeur
```

#### 🎨 Filtrer
```bash
GET /api/jobs/filter?region=Cotonou&domaine=informatique
```

#### 🚀 Lancer un scraping
```bash
POST /api/jobs/scrape
```

#### 📊 Statistiques
```bash
GET /api/jobs/stats
```

## 🏗️ Architecture

```
job-scraper-api/
├── app/
│   ├── __init__.py          # Factory Flask
│   ├── config.py            # Configuration
│   ├── extensions.py        # SQLAlchemy, Migrate
│   ├── models/
│   │   └── job_offer.py     # Modèle avec hash anti-doublon
│   ├── scrapers/
│   │   ├── base_scraper.py
│   │   └── emploibenin.py
│   ├── services/
│   │   ├── scraper_service.py
│   │   └── job_service.py
│   ├── routes/
│   │   └── jobs.py
│   └── utils/
│       └── cache.py
├── migrations/
├── .env
├── requirements.txt
└── run.py
```

## 🔐 Gestion des Doublons

### Stratégie Implémentée: Hash MD5

Chaque offre génère un **hash unique** basé sur:
- Titre (normalisé)
- Entreprise (normalisée)
- Site source

**Avantages:**
- ✅ Détection automatique à l'insertion
- ✅ Pas de nettoyage manuel nécessaire
- ✅ Historique complet conservé
- ✅ Performances optimales avec index

**Comportement:**
```python
# Si hash existe → UPDATE (is_active=TRUE, updated_at=NOW())
# Si nouveau → INSERT
```

### Nettoyage Automatique

**Marquer les anciennes offres comme inactives:**
```bash
POST /api/jobs/cleanup?days=90
```

Cela marque comme `is_active=FALSE` les offres non mises à jour depuis 90 jours, puis les supprime définitivement.

## 📊 Modèle de Données

```sql
CREATE TABLE job_offers (
    id INT PRIMARY KEY AUTO_INCREMENT,
    job_hash VARCHAR(32) UNIQUE NOT NULL,      -- Hash anti-doublon
    titre VARCHAR(255) NOT NULL,
    entreprise VARCHAR(255),
    localisation VARCHAR(100),
    site_source VARCHAR(50) NOT NULL,
    lien TEXT NOT NULL,
    date_publication DATE,
    date_scraping DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    
    INDEX idx_site_source (site_source),
    INDEX idx_localisation (localisation),
    INDEX idx_is_active (is_active)
);
```

## 🔧 Ajouter un Nouveau Scraper

1. Créer `app/scrapers/monsite.py`:
```python
from app.scrapers.base_scraper import BaseScraper

class MonSiteScraper(BaseScraper):
    def __init__(self):
        super().__init__("MonSite", "https://monsite.com")
    
    def scrape(self):
        jobs_data = []
        soup = self.fetch_page(self.base_url)
        
        # Votre logique de scraping ici
        
        return jobs_data
```

2. L'ajouter dans `app/scrapers/__init__.py`

3. L'ajouter dans `app/services/scraper_service.py`:
```python
from app.scrapers import MonSiteScraper

self.scrapers = [
    EmploiBeninScraper(),
    MonSiteScraper(),  # Nouveau
    # ...
]
```

## 📈 Tâches CRON Recommandées

```bash
# Scraping automatique toutes les 6 heures
0 */6 * * * curl -X POST http://localhost:5000/api/jobs/scrape

# Nettoyage mensuel
0 2 1 * * curl -X POST http://localhost:5000/api/jobs/cleanup?days=90
```

## 🐛 Debug

**Voir les logs de scraping:**
```bash
python run.py
# Les logs apparaissent dans le terminal
```

**Vérifier la base de données:**
```bash
mysql -u job_user -p job_scraper_db
SELECT COUNT(*), site_source FROM job_offers GROUP BY site_source;
```

## 🚀 Déploiement Production

1. Utiliser **Gunicorn** au lieu du serveur Flask de dev:
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

2. Configurer **Nginx** comme reverse proxy

3. Utiliser **Supervisor** pour gérer le processus

4. Mettre `FLASK_ENV=production` dans `.env`

## 📝 TODO

- [ ] Implémenter les scrapers Wiijob, BJemploi, JobBenin
- [ ] Ajouter authentification JWT pour certaines routes
- [ ] Dashboard web pour visualiser les statistiques
- [ ] Notifications email pour nouvelles offres
- [ ] Export CSV/Excel des offres

## 📄 Licence

MIT