# FraudGuard — Installation et Lancement

## Prerequis
- Python 3.9 ou plus recent

## 1. Installation des dependances

    pip install -r requirements.txt

## 2. Configuration de la cle API Groq

Ouvre le fichier `pages/assistant.py` et remplace a la ligne 10 :

    GROQ_API_KEY = "YOUR_GROQ_API_KEY_HERE"

par ta cle Groq disponible sur : https://console.groq.com/keys
(compte gratuit, pas de carte bancaire requise)

## 3. Lancement

    python app.py

Ouvre ensuite ton navigateur sur : http://localhost:8050

## Structure du projet

    fraudguard/
    app.py                   Point d entree principal + sidebar
    requirements.txt         Dependances Python
    components/
        styles.py            Couleurs, styles et composants partages
    pages/
        home.py              Page d accueil
        analyze.py           Formulaire + moteur de scoring IA + SHAP
        dashboard.py         Graphiques analytiques
        surveillance.py      Table des transactions avec filtres
        assistant.py         Chatbot connecte a l API Groq

## Modeles Groq disponibles (ligne 11 dans assistant.py)

    llama-3.3-70b-versatile   (recommande, le plus capable)
    mixtral-8x7b-32768        (contexte long)
    gemma2-9b-it              (plus rapide, plus leger)
