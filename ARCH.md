# Architecture API Scraping d'Offres d'Emploi

## 📁 Structure des Dossiers

```
job-scraper-api/
│
├── app/
│   ├── __init__.py
│   ├── config.py                 # Configuration (DB, cache, etc.)
│   ├── extensions.py             # Extensions Flask (SQLAlchemy, etc.)
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   └── job_offer.py          # Modèle SQLAlchemy
│   │
│   ├── scrapers/
│   │   ├── __init__.py
│   │   ├── base_scraper.py       # Classe de base
│   │   ├── emploibenin.py
│   │   ├── wiijob.py
│   │   ├── bjemploi.py
│   │   └── jobbenin.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── scraper_service.py    # Logique de scraping
│   │   └── job_service.py        # Logique métier des jobs
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── jobs.py               # Routes /api/jobs
│   │   └── stats.py              # Routes /api/stats
│   │
│   └── utils/
│       ├── __init__.py
│       ├── cache.py              # Gestion du cache
│       └── deduplication.py      # Détection de doublons
│
├── migrations/                    # Migrations Alembic
├── tests/
├── .env                          # Variables d'environnement
├── requirements.txt
├── run.py                        # Point d'entrée
└── README.md
```

## 🔧 Fichiers Principaux

### 1. `requirements.txt`
```txt
Flask==3.0.0
Flask-CORS==4.0.0
Flask-SQLAlchemy==3.1.1
Flask-Migrate==4.0.5
pymysql==1.1.0
cryptography==41.0.7
requests==2.31.0
beautifulsoup4==4.12.2
python-dotenv==1.0.0
```

### 2. `.env`
```env
# Base de données
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=votre_password
DB_NAME=job_scraper_db

# Configuration
FLASK_ENV=development
SECRET_KEY=votre_secret_key_tres_secure
CACHE_DURATION_MINUTES=30
```

### 3. `run.py`
```python
from app import create_app
from app.extensions import db

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    print("🚀 API Scraper d'Emploi démarrée")
    print("📍 http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
```

## 🎯 Stratégie Anti-Doublons

### Option 1: Hash Unique (Recommandé)
```python
import hashlib

def generate_job_hash(titre, entreprise, site_source):
    """Génère un hash unique pour identifier un job"""
    content = f"{titre.lower().strip()}|{entreprise.lower().strip()}|{site_source}"
    return hashlib.md5(content.encode()).hexdigest()
```

**Avantages:**
- Pas besoin de nettoyer la DB
- Détection automatique des doublons
- Historique conservé

### Option 2: Soft Delete avec Flag
```python
# Avant chaque scraping complet
UPDATE job_offers SET is_active = FALSE WHERE site_source = 'EmploiBenin';

# Après scraping
- Si job existe: UPDATE is_active = TRUE, updated_at = NOW()
- Si nouveau job: INSERT avec is_active = TRUE
```

### Option 3: Nettoyage Périodique
```python
# Supprimer les offres de plus de 90 jours
DELETE FROM job_offers 
WHERE date_publication < DATE_SUB(NOW(), INTERVAL 90 DAY);
```

## 📊 Schéma de Base de Données

```sql
CREATE TABLE job_offers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    job_hash VARCHAR(32) UNIQUE NOT NULL,  -- Hash MD5 pour unicité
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
    INDEX idx_date_publication (date_publication),
    INDEX idx_is_active (is_active)
);
```

## 🔄 Flux de Scraping avec Anti-Doublons

```
1. Lancer scraping
   ↓
2. Pour chaque offre scrapée:
   - Générer hash unique
   ↓
3. Vérifier si hash existe en DB
   ↓
4a. Si existe → UPDATE (updated_at, is_active=TRUE)
4b. Si nouveau → INSERT
   ↓
5. (Optionnel) Marquer anciennes offres comme inactives
   ↓
6. Retourner résultats
```

## 💡 Recommandation

**Utilisez la stratégie du Hash Unique** car:
- ✅ Pas de doublons jamais
- ✅ Historique complet
- ✅ Suivi des mises à jour
- ✅ Performances optimales avec index
- ✅ Pas de nettoyage manuel nécessaire

Pour le nettoyage, programmez un **CRON job mensuel** qui archive (ou supprime) les offres inactives depuis plus de 90 jours.