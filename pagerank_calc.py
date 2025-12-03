import networkx as nx
import json
import numpy as np
import os

def calculate_pagerank(damping_factor=0.85):
    print("Loading link graph...")
    
    if not os.path.exists('link_edges.json') or not os.path.exists('corpus_documents.json'):
        print("Error: Data files not found. Run crawler.py first.")
        return

    with open('link_edges.json', 'r') as f:
        edges = json.load(f)
        
    with open('corpus_documents.json', 'r') as f:
        doc_keys = json.load(f).keys()
        
    # Create Directed Graph
    G = nx.DiGraph()
    
    # Add all crawled pages as nodes
    G.add_nodes_from(doc_keys)
    
    # Add edges (only if both nodes are in our crawled set)
    valid_edges = 0
    for source, target in edges:
        if source in doc_keys and target in doc_keys:
            G.add_edge(source, target)
            valid_edges += 1
            
    print(f"Graph built: {G.number_of_nodes()} nodes, {valid_edges} valid edges.")

    # Calculate PageRank
    print("Running PageRank algorithm...")
    try:
        # max_iter increased for stability on larger graphs
        pr_scores = nx.pagerank(G, alpha=damping_factor, max_iter=100)
    except Exception as e:
        print(f"PageRank failed: {e}")
        return

    # Normalize Scores (Min-Max Normalization)
    print("Normalizing scores...")
    values = np.array(list(pr_scores.values()))
    
    if values.max() > values.min():
        norm_values = (values - values.min()) / (values.max() - values.min())
        # Create dictionary of {url: normalized_score}
        norm_pr = dict(zip(pr_scores.keys(), norm_values))
    else:
        # Fallback if all scores are identical
        norm_pr = {k: 0.5 for k in pr_scores}

    # Save to file
    with open('normalized_pagerank.json', 'w') as f:
        json.dump(norm_pr, f, indent=4)
        
    print("PageRank calculation complete! Saved to normalized_pagerank.json")

if __name__ == '__main__':
    calculate_pagerank()