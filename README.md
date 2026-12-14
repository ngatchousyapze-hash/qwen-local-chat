# Qwen Local • Assistant IA

Interface de chat locale et privée développée avec **Python** et **Streamlit**, connectée au modèle **Qwen 2.5 (3B)** via **Ollama**.

## Fonctionnalités
- Exécution 100 % locale et privée (aucune donnée envoyée sur le cloud)
- Réponses en temps réel (streaming)
- Sélection du rôle de l'assistant (Général, Code, Rédaction, Tuteur)
- Interface épurée avec suggestions de démarrage rapide

## Prérequis
- [Python 3.8+](https://www.python.org/)
- [Ollama](https://ollama.com/)

## Installation

1. **Télécharger le modèle Qwen 2.5 (3B) avec Ollama :**
   ```bash
   ollama pull qwen2.5:3b
