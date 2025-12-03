from flask import Flask, request, render_template_string
import json
from indexing import get_cosine_score

app = Flask(__name__)

# --- Configuration: Set your fixed weights here ---
WEIGHT_CONTENT = 0.7
WEIGHT_PAGERANK = 0.3

# Load PageRank scores
try:
    with open('normalized_pagerank.json', 'r') as f:
        PAGERANK_SCORES = json.load(f)
except FileNotFoundError:
    PAGERANK_SCORES = {}

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Sports Search Engine</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; max-width: 800px; margin: 40px auto; padding: 20px; background-color: #f9f9f9; }
        h1 { text-align: center; color: #333; }
        
        .search-container { 
            background: #fff; 
            padding: 30px; 
            border-radius: 10px; 
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            text-align: center;
            margin-bottom: 40px; 
        }
        
        input[type="text"] { 
            width: 70%; 
            padding: 12px; 
            font-size: 16px; 
            border: 2px solid #ddd; 
            border-radius: 5px; 
            margin-right: 10px;
        }
        
        input[type="submit"] { 
            padding: 12px 25px; 
            font-size: 16px; 
            background-color: #007bff; 
            color: white; 
            border: none; 
            border-radius: 5px; 
            cursor: pointer; 
            transition: background 0.3s;
        }
        input[type="submit"]:hover { background-color: #0056b3; }

        .result { 
            background: #fff;
            margin-bottom: 15px; 
            padding: 20px; 
            border-left: 5px solid #007bff; 
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            border-radius: 4px;
        }
        
        .url-link { 
            color: #1a0dab; 
            text-decoration: none; 
            font-size: 18px; 
            font-weight: 500;
        }
        .url-link:hover { text-decoration: underline; }
        
        .score-details { 
            color: #545454; 
            font-size: 0.9em; 
            margin-top: 8px; 
            background: #f1f3f4;
            display: inline-block;
            padding: 4px 8px;
            border-radius: 4px;
        }
    </style>
</head>
<body>
    <h1>🏀 NBA & Sports Search</h1>
    
    <div class="search-container">
        <form method="POST">
            <input type="text" name="query" placeholder="e.g., Raptors players stats" value="{{ query }}" required>
            <input type="submit" value="Search">
        </form>
    </div>

    {% if results %}
        {% for res in results %}
        <div class="result">
            <a class="url-link" href="{{ res.url }}" target="_blank">{{ res.title }}</a>
            <br>
            <div class="score-details">
                <strong>Total Score: {{ "%.4f" | format(res.final_score) }}</strong> 
                <span style="color: #ccc;">|</span>
                Content: {{ "%.4f" | format(res.vsm) }} 
                <span style="color: #ccc;">|</span>
                PageRank: {{ "%.4f" | format(res.pr) }}
            </div>
        </div>
        {% endfor %}
    {% endif %}
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def home():
    results = []
    query = ""

    if request.method == 'POST':
        query = request.form.get('query', '')
        
        # 1. Get Content Scores
        vsm_results = get_cosine_score(query)
        
        ranking = []
        for url, vsm_score in vsm_results:
            pr_score = PAGERANK_SCORES.get(url, 0.0)
            
            # 2. Calculate Final Score using Fixed Weights
            final_score = (WEIGHT_CONTENT * vsm_score) + (WEIGHT_PAGERANK * pr_score)
            
            # Format Title
            title = url.split('/')[-1].replace('_', ' ')
            
            ranking.append({
                'url': url, 
                'title': title,
                'final_score': final_score, 
                'vsm': vsm_score, 
                'pr': pr_score
            })
        
        # 3. Sort
        ranking.sort(key=lambda x: x['final_score'], reverse=True)
        results = ranking[:20]

    return render_template_string(HTML, query=query, results=results)

if __name__ == '__main__':
    app.run(debug=True, port=5000)