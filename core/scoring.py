import re

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

TOKEN = r"[a-z0-9+#.]*[a-z0-9+#]"


def words(text):
    return re.findall(TOKEN, text.lower())


def rank(jd, resumes):
    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), token_pattern=TOKEN)
    X = vec.fit_transform([jd] + [text for _, text in resumes])
    terms = vec.get_feature_names_out()
    weights = X[0].toarray()[0]
    keys = [i for i in weights.argsort()[::-1][:30] if weights[i] > 0]
    similarity = cosine_similarity(X[0], X[1:])[0]

    rows = []
    for n, (name, text) in enumerate(resumes):
        have = X[n + 1].toarray()[0]
        hit = [terms[i] for i in keys if have[i] > 0]
        miss = [terms[i] for i in keys if have[i] == 0]
        coverage = len(hit) / max(len(keys), 1)
        rows.append({
            "Resume": name,
            "Score": round(100 * (0.6 * coverage + 0.4 * similarity[n]), 1),
            "Keyword match": round(100 * coverage, 1),
            "Similarity": round(100 * similarity[n], 1),
            "Words": len(words(text)),
            "Matched": ", ".join(hit),
            "Missing": ", ".join(miss),
        })
    return pd.DataFrame(rows).sort_values("Score", ascending=False)


def ats_check(text):
    n = len(words(text))

    def has(pattern):
        return bool(re.search(pattern, text, re.I))

    checks = [
        ("Text can be read", n > 50, 15),
        ("Email address", has(r"\S+@\S+\.\S+"), 10),
        ("Phone number", has(r"\+?\d[\d\s()-]{8,}\d"), 10),
        ("Summary or objective", has("summary|objective|profile"), 10),
        ("Experience or projects", has("experience|employment|projects"), 15),
        ("Education", has("education|qualification"), 10),
        ("Skills", has("skills"), 10),
        ("Action verbs", has(r"\b(built|led|developed|managed|improved|created|designed)\b"), 10),
        ("Measurable results", has(r"\d+\s*%|[₹$]\s*\d+"), 5),
        ("Length of 300 to 900 words", 300 <= n <= 900, 5),
    ]
    score = sum(points for _, ok, points in checks if ok)
    return score, [(label, ok) for label, ok, _ in checks]