# Détails des Sprints - Projet Chatbot L-Mobile

## Vue d'Ensemble des Sprints

Le projet est planifié sur 2 mois avec 4 sprints de 2 semaines chacun. Chaque sprint suit la méthodologie Scrum avec des cérémonies quotidiennes, des revues et des rétrospectives.

### Sprint 1: Configuration et Fonctionnalités de Base (Semaines 1-2)
**Objectif:** Mettre en place l'environnement de développement et implémenter les fonctionnalités de base du chatbot.

**User Stories:**
- En tant que développeur, je veux configurer l'environnement Python avec toutes les dépendances
- En tant qu'utilisateur, je veux que le chatbot charge les PDF de manière efficace en mémoire
- En tant que développeur, je veux initialiser le système de stockage vectoriel ChromaDB
- En tant que développeur, je veux implémenter le chargement à la demande des pages PDF

**Tâches Techniques:**
- Installation et configuration de Python 3.8+
- Configuration des variables d'environnement
- Création de la classe SimpleOnDemandChatbot
- Implémentation de load_pdf_info()
- Implémentation de get_page_text() avec cache
- Tests unitaires de base

**Critères d'Acceptation:**
- Environnement virtuel configuré avec toutes les dépendances
- PDF chargé avec informations de base (nombre de pages)
- Cache des pages fonctionnel
- Tests de chargement réussis

### Sprint 2: Indexation et Recherche (Semaines 3-4)
**Objectif:** Implémenter le système d'indexation vectorielle et la recherche de documents.

**User Stories:**
- En tant qu'utilisateur, je veux indexer les documents PDF de manière incrémentale
- En tant que développeur, je veux chunker le texte avec chevauchement pour une meilleure recherche
- En tant qu'utilisateur, je veux effectuer des recherches vectorielles précises
- En tant que système, je veux optimiser l'utilisation mémoire pendant l'indexation

**Tâches Techniques:**
- Implémentation d'embed_texts_batch() avec SentenceTransformers
- Développement de _chunk_text() avec chevauchement
- Création d'index_pdf_to_vectorstore() avec traitement page par page
- Implémentation de search_vectors() pour la recherche vectorielle
- Optimisation des batches d'embeddings
- Tests d'indexation et de recherche

**Critères d'Acceptation:**
- Indexation complète d'un PDF de test
- Recherche vectorielle fonctionnelle avec scores de similarité
- Utilisation mémoire optimisée (< 500MB pour documents moyens)
- Résultats de recherche pertinents pour les requêtes de test

### Sprint 3: Génération de Réponses et Traitement d'Images (Semaines 5-6)
**Objectif:** Intégrer la génération de réponses IA et le traitement intelligent des images.

**User Stories:**
- En tant qu'utilisateur, je veux recevoir des réponses contextuelles basées sur les documents
- En tant que développeur, je veux intégrer l'API OpenAI pour la génération de réponses
- En tant qu'utilisateur, je veux voir des images pertinentes extraites des pages
- En tant que système, je veux évaluer la pertinence des images avec l'IA

**Tâches Techniques:**
- Intégration de l'API OpenAI pour chat()
- Implémentation de caption_image() avec BLIP local et fallback OpenAI
- Développement d'extract_images_from_page()
- Création d'evaluate_image_relevance_with_llm()
- Optimisation des prompts pour de meilleures réponses
- Tests d'extraction et de captioning d'images

**Critères d'Acceptation:**
- Réponses générées avec citations de pages
- Images extraites automatiquement des pages pertinentes
- Captions d'images précises (BLIP ou OpenAI)
- Évaluation de pertinence des images fonctionnelle
- Réponses incluant des images pertinentes quand approprié

### Sprint 4: API, Extension et Déploiement (Semaines 7-8)
**Objectif:** Développer l'API REST, l'extension navigateur et finaliser le déploiement.

**User Stories:**
- En tant qu'utilisateur, je veux interagir avec le chatbot via une API REST
- En tant que développeur, je veux créer une extension navigateur pour faciliter l'utilisation
- En tant qu'utilisateur, je veux une interface utilisateur intuitive
- En tant que système, je veux être déployé et opérationnel

**Tâches Techniques:**
- Développement du serveur FastAPI avec endpoints (/chat, /index, /status)
- Création de l'extension Chrome/Edge (manifest.json, popup.html, popup.js)
- Implémentation de la logique JavaScript pour l'extension
- Optimisations de performance et gestion d'erreurs
- Tests d'intégration complets
- Configuration du déploiement

**Critères d'Acceptation:**
- API REST fonctionnelle avec tous les endpoints
- Extension navigateur installable et opérationnelle
- Interface utilisateur responsive
- Tests de performance réussis
- Documentation de déploiement complète
- Déploiement réussi en environnement de test

## Métriques de Suivi par Sprint

### Sprint 1
- Tâches terminées: 8/8
- Tests unitaires: 85% couverture
- Temps de chargement PDF: < 5 secondes
- Utilisation mémoire: < 200MB

### Sprint 2
- Précision de recherche: > 90%
- Temps d'indexation: < 10 minutes pour 100 pages
- Taille du vector store: optimisée
- Résultats de recherche: top-5 pertinents

### Sprint 3
- Qualité des réponses: évaluée par tests utilisateurs
- Précision des captions: > 80%
- Temps de génération de réponse: < 3 secondes
- Images pertinentes: > 70% des cas

### Sprint 4
- Temps de réponse API: < 2 secondes
- Taux de succès des requêtes: > 95%
- Compatibilité extension: Chrome/Edge
- Uptime du système: > 99%

## Risques et Mitigation

- **Risque:** Dépendance à l'API OpenAI
  - Mitigation: Implémentation de fallbacks et cache local

- **Risque:** Performance avec gros PDF
  - Mitigation: Optimisation mémoire et traitement par lots

- **Risque:** Complexité de l'extraction d'images
  - Mitigation: Tests approfondis et gestion d'erreurs

- **Risque:** Compatibilité de l'extension
  - Mitigation: Tests sur multiples navigateurs

## Cérémonies Scrum

### Daily Standup (15 minutes quotidiens)
- Qu'ai-je fait hier ?
- Que vais-je faire aujourd'hui ?
- Y a-t-il des obstacles ?

### Sprint Planning (2 heures en début de sprint)
- Définition des objectifs du sprint
- Sélection des user stories du backlog
- Estimation des efforts

### Sprint Review (1 heure en fin de sprint)
- Démonstration des fonctionnalités terminées
- Feedback des parties prenantes
- Mise à jour du backlog produit

### Sprint Retrospective (1 heure en fin de sprint)
- Qu'est-ce qui s'est bien passé ?
- Qu'est-ce qui peut être amélioré ?
- Actions d'amélioration pour le prochain sprint

## Rôles dans l'Équipe

- **Product Owner:** Responsable de la vision produit et des priorités
- **Scrum Master:** Facilite les cérémonies et retire les obstacles
- **Développeur:** Implémente les fonctionnalités techniques
- **Testeur:** Assure la qualité et effectue les tests

Ce plan de sprints assure une livraison itérative et incrémentale du chatbot L-Mobile tout en maintenant la qualité et la performance attendues.
