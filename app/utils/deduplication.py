import hashlib

def generate_job_hash(titre, entreprise, site_source):
    """Génère un hash unique pour identifier un job"""
    content = f"{titre.lower().strip()}|{entreprise.lower().strip()}|{site_source}"
    return hashlib.md5(content.encode()).hexdigest()

def is_duplicate(job_data, existing_hashes):
    """Vérifie si une offre d'emploi est un doublon"""
    job_hash = generate_job_hash(
        job_data['titre'],
        job_data['entreprise'],
        job_data['site_source']
    )
    return job_hash in existing_hashes