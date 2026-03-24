# Hate-Speech-Detection-NLP-Pipeline
![Python](https://img.shields.io/badge/python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Dash](https://img.shields.io/badge/Dash-2.0-008DE4?style=for-the-badge&logo=plotly&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/Numpy-013243?style=for-the-badge&logo=numpy&logoColor=white)
![NLP](https://img.shields.io/badge/NLP-SpaCy_|_Gensim_|_NLTK-4B8BBE?style=for-the-badge)
![ML](https://img.shields.io/badge/ML-Scikit--Learn-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)
![UI](https://img.shields.io/badge/GUI-PySide6-41CD52?style=for-the-badge&logo=qt&logoColor=white)
![Executive_Summary](https://img.shields.io/badge/Research-Executive_Summary-red?style=for-the-badge&logo=adobe-acrobat-reader&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

*A Real-Time Social Media Analytics Pipeline & Dashboard*

*Paris 8 University - 2022 Original*

*Authors: Imen L'Hocine Mecerrem, Victor Matalonga, Mickaël D. Pernet*

*2026 Refactored for Translation.*

---

## 📄 Abstract 

(*Hybrid_NLP_Pipeline_for_Hate_Speech_Detection_From_Unsupervised_Anomaly_Discovery_to_Transformer-based_Inference.pdf*)

*This research presents a modular infrastructure for detecting hate speech in French social media streams. By shifting from traditional keyword filtering to an Unsupervised Anomaly Discovery approach using Local Outlier Factor (LOF), the system identifies toxic content as a statistical deviation in semantic density. The pipeline integrates high-frequency data ingestion, a hybrid NLP processing engine, and a visual analytics dashboard to provide a comprehensive framework for real-time linguistic monitoring.*

## 📌 Overview
This repository serves as the Strategic & Technical Hub for the research: "Hybrid NLP Pipeline for Hate Speech Detection: From Unsupervised Anomaly Discovery to Transformer-based Inference." It functions as a near real-time analytical engine, providing the framework to transform raw social media streams into structured scientific intelligence focused on French linguistic toxicity.
* **Executive Summary (PDF)**: The theoretical and methodological framework.
* **Analysis Engine**: The detection engine.
* **Monitoring**: The Dash/Plotly interface for result exploitation and monitoring.

## 🛠 Tech Stack

* **Language**: Python 3.9+

📡 1. Data Ingestion (UScrap Engine)
* **Core**: Multi-threaded Python architecture for high-frequency harvesting.
* **API**: Tweepy (v2) with autonomous rate-limit orchestration.
* **UI**: PySide6 (Qt).
* **Persistence**: Raw data injection via Psycopg2.

🧠 2. NLP & Machine Learning Pipeline
* **Linguistic Engines**: SpaCy (fr_core_news_sm) and NLTK (SnowballStemmer).
* **Vectorization**: Gensim (Word2Vec) for semantic mapping.
* **Anomaly Detection**: Scikit-Learn implementing Local Outlier Factor (LOF, K-Means, isolation forest) to detect hate speech as a statistical outlier.
* **Processing**: Specialized Regex filters for French Unicode and PII (Personal Identifiable Information) sanitization.

📊 3. Visual Analytics
* **Framework**: Plotly Dash & Flask.
* **Data Handling**: Pandas & NumPy for time-series aggregation.
* **ORM**: SQLAlchemy for structured database queries.


## 🏗️ System Architecture

The framework operates as a high-performance data pipeline, moving from raw ingestion to unsupervised machine learning and live visualization.

1. **Ingestion Engine (UScrap)**: A multi-threaded harvester optimized for the Twitter API (v2). It utilizes independent worker threads to maintain high-frequency collection of French social media streams while preserving UI responsiveness via PySide6.
2. **Processing & Storage Layer**: A relational PostgreSQL core managed by SQLAlchemy. This layer performs automated data cleaning, PII sanitization (GDPR compliant), and indexing via Pandas to prepare datasets for both regex-based filters and ML inference.
3. **Analytics & Visualization Layer**: A dynamic Dash (Plotly/Flask) application providing an interactive window into the engine's outputs:

    * **Near Real-Time Monitoring**: Live tracking of linguistic trends and volume.
    * **Anomaly-Based Categorization**: Distinguishing hate speech types (Racism, Homophobia, etc.) using Local Outlier Factor (LOF) and optimized French regex patterns.
    * **Lexical Density**: Multi-dimensional frequency analysis and dynamic WordCloud generation.

## 🧩 The Ecosystem

The research is supported by three interconnected modules:
* **[UScrap2Gather-Multithread-Engine](https://github.com/MickaelDP/UScrap2Gather-Multithread-Engine)**: The ingestion layer. A high-frequency scraper capable of harvesting millions of tweets with relational integrity.
* **[NLP-Exploratory-Pipeline-HateSpeech](https://github.com/MickaelDP/NLP-Exploratory-Pipeline-HateSpeech)**: The Analytical Core. This module performs the primary linguistic audit, implementing Local Outlier Factor (LOF) and K-Means to identify hate speech as a statistical anomaly within French discourse.
* **Hate-Speech-Detection-NLP-Pipeline** (*This Repository*): This module integrates the full research process. It hosts the Executive Summary PDF and provides the project's Visual Analytics files (Dash/Plotly) and analysis engine.

