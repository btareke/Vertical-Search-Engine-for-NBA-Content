from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import json
import numpy as np
import os

print("Loading corpus for indexing...")

# Load data
if not os.path.exists('corpus_documents.json'):
    print("Error: corpus_documents.json not found. Run crawler.py first.")
    DOCUMENTS = {}
else:
    with open('corpus_documents.json', 'r', encoding='utf-8') as f:
        DOCUMENTS = json.load(f)

DOC_URLS = list(DOCUMENTS.keys())
DOC_TEXTS = list(DOCUMENTS.values())

# Initialize Vectorizer (with stop words removal)
# This creates the Inverted Index structure internally
vectorizer = TfidfVectorizer(stop_words='english')

# Build the TF-IDF Matrix (Fit and Transform)
if DOC_TEXTS:
    print("Building TF-IDF Matrix...")
    tfidf_matrix = vectorizer.fit_transform(DOC_TEXTS)
    print(f"Index built: {tfidf_matrix.shape[0]} documents, {tfidf_matrix.shape[1]} terms.")
else:
    tfidf_matrix = None

def get_cosine_score(query_text):
    """
    Calculates cosine similarity between query and all docs.
    Returns sorted list of (url, score).
    """
    if tfidf_matrix is None:
        return []

    # Transform query to vector
    query_vec = vectorizer.transform([query_text])
    
    # Calculate Cosine Similarity
    # Returns an array of shape (1, n_docs)
    cosine_scores = cosine_similarity(query_vec, tfidf_matrix).flatten()
    
    # Filter and sort results
    results = []
    for i, score in enumerate(cosine_scores):
        if score > 0:
            results.append((DOC_URLS[i], float(score)))
            
    results.sort(key=lambda x: x[1], reverse=True)
    return results

if __name__ == '__main__':
    # Simple test
    test_q = "Toronto Raptors players"
    print(f"Testing query: '{test_q}'")
    print(get_cosine_score(test_q)[:3])