Mini Search Engine Project
Course: CPS842 - Information Retrieval Language: Python 3 Libraries: flask, scikit-learn, networkx, beautifulsoup4, numpy, requests

Project Overview
This project is a fully functional, vertical search engine focused on NBA Basketball (specifically the Toronto Raptors) and Wikipedia data. It implements the complete Information Retrieval pipeline:

Crawling: A polite, resilient crawler that respects robots.txt.

Indexing: Vector Space Model (VSM) using TF-IDF.

Link Analysis: PageRank algorithm for authority scoring.

Retrieval: A Web Interface combining Content Relevance (VSM) and Link Popularity (PageRank).

How to Run the Program
The system is modular. You must run the scripts in the following order to generate the necessary data files before launching the search engine.

1. Install Prerequisites
Run the following command in your terminal to install the required libraries:

pip install requests beautifulsoup4 scikit-learn networkx numpy flask

2. Run the Crawler
Downloads 500 pages starting from the seed set, extracting text and link structure.

Command: python crawler.py

What it does: Crawls Wikipedia politely (1s delay).

Output: Creates "corpus_documents.json" (raw text) and "link_edges.json" (graph connections).

Note: This step takes approx. 10-15 minutes due to the politeness delay.

3. Build the Index (Test)
Verifies that the text data can be processed into a TF-IDF matrix.

Command: python indexing.py

What it does: Loads the corpus and vectorizes the documents using scikit-learn.

4. Calculate PageRank
Constructs the link graph and computes authority scores.

Command: python pagerank_calc.py

What it does: Builds a Directed Graph from the edge list, runs the Power Iteration algorithm, and normalizes scores (0 to 1).

Output: Creates "normalized_pagerank.json".

5. Launch Search Engine
Starts the Flask web server.

Command: python app.py

Usage: Open your browser to http://127.0.0.1:5000/

Features: Enter a query (e.g., "Raptors roster") to see ranked results.

Technical Implementation & Design Decisions
1. Solving the Robots.txt Challenge
Ethical crawling was a primary requirement. Standard Python scripts are often blocked by Wikipedia.

Problem: Wikipedia returns 403 Forbidden to generic urllib user agents.

Solution: We implemented a custom wrapper around urllib.robotparser. We define a custom User-Agent: "StudentProjectBot/1.0". The crawler checks the robots.txt rules for that specific domain before every single download.

2. Crawling Strategy
Algorithm: Breadth-First Search (BFS) using a Queue.

Robustness: The crawler handles 429 (Rate Limit) and 403 (Forbidden) errors by logging them and skipping to the next URL in the queue, ensuring the process doesn't crash mid-crawl.

Politeness: A mandatory time.sleep(1.0) is enforced between requests to the same domain.

3. Indexing (VSM)
Model: Vector Space Model (VSM).

Weighting: TF-IDF (Term Frequency-Inverse Document Frequency) via TfidfVectorizer.

Similarity: Cosine Similarity is used to rank documents based on query overlap.

4. PageRank Implementation
Graph Construction: We use NetworkX to create a Directed Graph where nodes are URLs and edges are hyperlinks.

Algorithm: Power Iteration Method with a damping factor of d=0.85.

Normalization: Raw PageRank scores are often extremely small (e.g., 0.0004). We apply Min-Max Normalization to scale all scores between 0 and 1 so they are comparable to the VSM scores.

5. Final Ranking Formula
The search engine returns a ranked list based on a linear combination of the two scores:

Final Score = (w1 * VSM Score) + (w2 * PageRank Score)

We utilize a standard split of w1 = 0.7 (Content) and w2 = 0.3 (Popularity). This ensures that while results must be relevant to the text query, authoritative pages float to the top.