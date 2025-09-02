# Rapport du Projet : Simple On-Demand L-Mobile Chatbot

## Contexte du Projet

Le stage s'inscrit dans le cadre du Projet de Fin d'Études et consiste à développer un prototype nommé « Simple On-Demand L-Mobile Chatbot ». Ce prototype vise à faciliter la recherche d'information dans des documents PDF volumineux en combinant indexation locale, embeddings et génération de réponses contextuelles (RAG), tout en restant économe en mémoire. L'enjeu principal est de fournir une solution exploitable par L-Mobile Tunisie qui charge et traite les pages à la demande, conserve un vecteur-store persistant et propose un flux d'extraction d'images et de captioning adapté aux usages industriels.

## Problématique

Dans l'environnement du client, la remontée d'information fiable et en temps utile est difficile à garantir : les documents PDF longs rendent la recherche coûteuse en mémoire, la réindexation complète après chaque modification est non viable, et l'absence d'un suivi granulaire des extraits et images pénalise la traçabilité et l'analyse rapide des non-conformités. Il faut donc concevoir un pipeline qui limite l'empreinte mémoire en traitant page-par-page, qui autorise l'indexation incrémentale par doc_id, et qui assure des réponses contextualisées et traçables sans dépendre exclusivement de services externes.

## Étude de l'Existant

Dans le domaine de la recherche d'information dans des documents volumineux et de l'intelligence artificielle conversationnelle, plusieurs solutions et technologies existent déjà. Les chatbots traditionnels basés sur des règles ou des arbres de décision montrent leurs limites face à des documents complexes comme les PDF techniques de L-Mobile. Les moteurs de recherche classiques (Elasticsearch, Solr) offrent de bonnes performances pour la recherche textuelle, mais manquent souvent de compréhension sémantique profonde.

Les avancées récentes en intelligence artificielle, notamment les modèles de langage comme GPT et les techniques de Retrieval-Augmented Generation (RAG), ouvrent de nouvelles perspectives. Des solutions comme LangChain ou LlamaIndex proposent des frameworks pour construire des applications RAG, permettant d'enrichir les réponses des LLM avec des données externes pertinentes. Cependant, ces solutions sont souvent conçues pour des environnements cloud et peuvent être gourmandes en ressources.

Dans le contexte spécifique de L-Mobile, qui développe des solutions logicielles pour la traçabilité industrielle, la documentation technique comprend souvent des schémas, diagrammes et spécifications complexes. Les solutions existantes de recherche dans les PDF (comme Adobe Acrobat, Foxit Reader) se limitent généralement à la recherche textuelle basique, sans compréhension du contexte ou extraction intelligente d'images.

Les briques technologiques identifiées pour ce projet répondent précisément à ces besoins :

- **PyMuPDF (fitz)** : Permet une lecture efficace des PDF page par page, idéale pour les documents volumineux sans charger tout le contenu en mémoire.
- **Sentence-Transformers** : Fournit des modèles d'embeddings locaux légers, adaptés aux contraintes mémoire et permettant une recherche sémantique précise.
- **ChromaDB** : Offre un stockage vectoriel persistant utilisant DuckDB+Parquet, optimisé pour les environnements avec ressources limitées.
- **BLIP et OpenAI Vision** : Solutions de captioning d'images, l'une locale (BLIP) pour l'indépendance, l'autre cloud (OpenAI) pour la robustesse.
- **FastAPI** : Framework léger pour l'API REST, permettant une intégration facile avec d'autres systèmes.
- **Gestion d'environnement** : Variables d'environnement pour une configuration flexible et sécurisée.

Ces technologies, combinées de manière innovante, permettent de créer un chatbot capable de comprendre et répondre aux questions complexes sur la documentation L-Mobile, tout en respectant les contraintes industrielles de performance et de sécurité.

## Description du Prototype

Le prototype « Simple On-Demand L-Mobile Chatbot » est une application Python qui implémente un système de recherche intelligente dans des documents PDF volumineux. Il utilise une architecture RAG (Retrieval-Augmented Generation) pour fournir des réponses contextuelles basées sur le contenu extrait des PDF, tout en optimisant l'utilisation de la mémoire grâce à un chargement à la demande des pages.

### Fonctionnalités Principales

1. **Chargement à la Demande des Pages PDF** : Seules les pages pertinentes sont chargées en mémoire, limitant ainsi l'empreinte mémoire.
2. **Indexation Incrémentale** : Possibilité d'indexer de nouveaux documents ou de mettre à jour l'index existant sans réindexation complète.
3. **Recherche Vectorielle** : Utilisation d'embeddings pour une recherche sémantique précise dans le contenu des documents.
4. **Extraction et Captioning d'Images** : Extraction automatique des images des pages pertinentes et génération de descriptions textuelles.
5. **API REST** : Interface FastAPI pour l'interaction avec le chatbot.
6. **Extension Navigateur** : Interface utilisateur intégrée dans le navigateur pour une utilisation facile.

### Architecture

L'architecture du système est composée de plusieurs modules :

- **SimpleOnDemandChatbot** : Classe principale gérant la logique du chatbot, l'indexation et la recherche.
- **Serveur FastAPI** : API REST exposant les fonctionnalités du chatbot.
- **Vector Store Persistant** : Stockage des embeddings à l'aide de ChromaDB.
- **Extracteur d'Images** : Module pour l'extraction et le traitement des images.
- **Extension Navigateur** : Interface utilisateur pour l'interaction avec le système.

## Technologies Utilisées

- **Python 3.8+** : Langage de programmation principal.
- **PyMuPDF (fitz)** : Pour la lecture et l'extraction de contenu des PDF.
- **Sentence-Transformers** : Pour la génération d'embeddings locaux.
- **ChromaDB** : Base de données vectorielle persistante.
- **FastAPI** : Framework pour l'API REST.
- **OpenAI API** : Pour la génération de réponses et le captioning d'images (optionnel).
- **Transformers (BLIP)** : Pour le captioning d'images local.
- **Uvicorn** : Serveur ASGI pour FastAPI.

## Étapes de Base pour l'Implémentation du Projet

Voici les étapes fondamentales pour développer et déployer le prototype Simple On-Demand L-Mobile Chatbot :

### 1. Configuration de l'Environnement

- Installer Python 3.8+ et créer un environnement virtuel.
- Installer les dépendances via `pip install -r requirements.txt`.
- Configurer les variables d'environnement (clé API OpenAI, chemins, etc.) dans un fichier `.env`.

### 2. Initialisation du Chatbot

- Créer la classe `SimpleOnDemandChatbot` avec les configurations de base.
- Initialiser le client OpenAI et les modèles d'embeddings.
- Configurer le stockage vectoriel avec ChromaDB.

### 3. Chargement et Traitement des PDF

- Implémenter la méthode `load_pdf_info()` pour charger les informations de base du PDF sans charger tout le contenu.
- Développer `get_page_text()` pour récupérer le texte d'une page spécifique avec mise en cache.

### 4. Indexation des Documents

- Implémenter `index_pdf_to_vectorstore()` pour indexer le PDF page par page.
- Utiliser le chunking du texte avec chevauchement pour une meilleure recherche.
- Générer des embeddings par petits lots pour optimiser l'utilisation mémoire.

### 5. Recherche et Récupération

- Développer `search_vectors()` pour effectuer des recherches vectorielles.
- Implémenter une recherche de fallback basée sur le texte brut si nécessaire.

### 6. Génération de Réponses

- Intégrer l'API OpenAI pour générer des réponses contextuelles basées sur les chunks récupérés.
- Assurer la citation des sources (numéros de pages) dans les réponses.

### 7. Extraction et Traitement des Images

- Implémenter `extract_images_from_page()` pour extraire les images des pages pertinentes.
- Développer `caption_image()` utilisant BLIP localement ou OpenAI Vision en fallback.
- Évaluer la pertinence des images avec `evaluate_image_relevance_with_llm()`.

### 8. Développement de l'API REST

- Créer un serveur FastAPI avec les endpoints suivants :
  - `/` : Endpoint racine avec informations sur l'API.
  - `/status` : Statut du chatbot et statistiques.
  - `/chat` : Endpoint principal pour poser des questions.
  - `/index` : Endpoint pour indexer de nouveaux documents.
  - `/test` : Endpoint de test.

### 9. Développement de l'Extension Navigateur

- Créer les fichiers de l'extension Chrome/Edge :
  - `manifest.json` : Configuration de l'extension.
  - `popup.html` : Interface utilisateur popup.
  - `popup.js` : Logique JavaScript pour l'interaction.
  - `background.js` : Script de fond pour la communication.
  - `content.js` : Script de contenu pour l'injection.

### 10. Optimisations et Tests

- Implémenter la mise en cache des pages pour améliorer les performances.
- Ajouter la gestion des erreurs et la journalisation.
- Développer des tests unitaires et d'intégration.
- Optimiser l'utilisation mémoire et les temps de réponse.

### 11. Déploiement

- Configurer le serveur pour le déploiement (variables d'environnement, ports, etc.).
- Tester l'extension dans le navigateur cible.
- Documenter l'installation et l'utilisation.

## Conclusion

Le prototype Simple On-Demand L-Mobile Chatbot représente une solution innovante pour la recherche d'information dans des documents PDF volumineux. En combinant des technologies de pointe comme les embeddings locaux, le stockage vectoriel persistant et l'extraction intelligente d'images, le système offre des performances optimales tout en respectant les contraintes de mémoire.

Les étapes d'implémentation décrites ci-dessus fournissent une base solide pour le développement du projet, en s'appuyant sur les briques existantes identifiées dans l'étude préalable. Le prototype démontre la faisabilité d'une solution RAG économe en ressources, adaptée aux besoins industriels de L-Mobile Tunisie.

Ce projet illustre l'importance de l'intégration cohérente de technologies open-source pour répondre à des problématiques complexes de recherche d'information, tout en maintenant une approche pragmatique et scalable.
