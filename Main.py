import requests
import time
import random
import string

BASE_URL = "https://api.mail.tm"

def random_string(length=10):
    """Génère une chaîne aléatoire pour login/mdp"""
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))

def create_account():
    """Crée une adresse email temporaire sur mail.tm"""
    email = f"{random_string()}@{get_domain()}"
    password = random_string(12)

    resp = requests.post(
        f"{BASE_URL}/accounts",
        json={"address": email, "password": password}
    )

    if resp.status_code not in [200, 201]:
        raise Exception(f"Erreur création compte : {resp.status_code} - {resp.text}")

    print(f"📩 Email temporaire créé : {email}")
    return email, password

def get_domain():
    """Récupère un domaine disponible"""
    resp = requests.get(f"{BASE_URL}/domains")
    if resp.status_code != 200:
        raise Exception(f"Erreur récupération domaines : {resp.status_code}")
    domains = resp.json()["hydra:member"]
    return random.choice(domains)["domain"]

def login_account(email, password):
    """Connexion et récupération du token"""
    resp = requests.post(
        f"{BASE_URL}/token",
        json={"address": email, "password": password}
    )
    if resp.status_code != 200:
        raise Exception(f"Erreur connexion : {resp.status_code} - {resp.text}")
    return resp.json()["token"]

def check_inbox(token):
    """Vérifie la boîte de réception"""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/messages", headers=headers)
    if resp.status_code != 200:
        raise Exception(f"Erreur récupération messages : {resp.status_code}")
    return resp.json()["hydra:member"]

def read_email(token, msg_id):
    """Lit un email spécifique"""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/messages/{msg_id}", headers=headers)
    if resp.status_code != 200:
        raise Exception(f"Erreur lecture message : {resp.status_code}")
    return resp.json()

if __name__ == "__main__":
    try:
        email, password = create_account()
        token = login_account(email, password)

        print("\n🔍 En attente de nouveaux messages (CTRL+C pour arrêter)...")
        while True:
            inbox = check_inbox(token)
            if inbox:
                print(f"\n📬 {len(inbox)} message(s) trouvé(s) 😊")
                for msg in inbox:
                    print(f"ID: {msg['id']} | De: {msg['from']['address']} | Sujet: {msg['subject']}")
                    message = read_email(token, msg['id'])
                    print(f"---\n{message.get('text', '(Pas de texte)')}\n---")
                break
            else:
                print("Pas de nouveaux messages...")
            time.sleep(5)

    except KeyboardInterrupt:
        print("\n⏹ Arrêt du programme.")
    except Exception as e:
        print(f"❌ Erreur : {e}")
