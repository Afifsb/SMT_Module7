
# ---------------------------------------------------------------------------
# IMPORTS
# ---------------------------------------------------------------------------
import re
import math
import json
import random
import string
from datetime import datetime, timedelta
from collections import Counter, defaultdict

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns

# Global chart style
plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor":   "#F8F9FA",
    "axes.grid":        True,
    "grid.color":       "#DDDDDD",
    "font.family":      "DejaVu Sans",
    "axes.spines.top":  False,
    "axes.spines.right":False,
})
random.seed(42)

BRAND    = "Apple"
PRODUCTS = ["iPhone 15", "MacBook Pro", "iPad Air", "Apple Watch", "AirPods Pro",
            "Vision Pro", "iMac", "Apple TV", "HomePod", "iOS 17"]

COLORS = {
    "positive": "#2ECC71",
    "negative": "#E74C3C",
    "neutral":  "#95A5A6",
    "brand":    "#1A73E8",
    "accent":   "#F39C12",
}


# ===========================================================================
# MODULE 1 – DATA COLLECTION (Multi-source synthetic generator)
# ===========================================================================

def collect_data(n_total: int = 700) -> pd.DataFrame:
    """
    Simulate multi-source data collection from:
      - Social Media posts  (Twitter, Instagram, Reddit) – 350 docs
      - News Articles       (Tech news portals)          – 200 docs
      - User Reviews        (App Store, Amazon)          – 150 docs

    Each document has realistic text, metadata, and engagement metrics.
    Returns a unified DataFrame with 700 documents.
    """
    print("[MODULE 1] Collecting data from multiple sources...")

    # ── Social Media Templates ───────────────────────────────────────────
    sm_positive = [
        "Just upgraded to {product} and I'm absolutely blown away! {brand} never disappoints. #Apple #Tech",
        "The new {product} from {brand} is a game changer. Battery life is incredible! Highly recommend.",
        "{brand}'s {product} is hands down the best device I've ever owned. Worth every penny!",
        "Loving my new {product}! The camera quality is outstanding. Thank you {brand}! #iPhonePhotography",
        "{product} arrived today and it's stunning. {brand} really outdid themselves this time!",
        "Five stars for {product}. {brand} continues to set the gold standard in tech. #AppleFan",
        "The performance of {product} is unreal. {brand} is simply ahead of everyone else.",
        "Switched from Android to {product} and I'll never go back. {brand} ecosystem is seamless!",
        "Customer service at {brand} was exceptional when setting up my {product}. So impressed!",
        "The {product} display is absolutely gorgeous. {brand} attention to detail is unmatched.",
    ]
    sm_negative = [
        "Deeply disappointed with my {product}. Overheats constantly. {brand} needs to fix this ASAP!",
        "{brand}'s {product} is ridiculously overpriced for what you get. Switching to Samsung.",
        "My {product} stopped working after 2 months. {brand} customer service was no help at all.",
        "The battery on my {product} drains so fast. {brand} really dropped the ball here.",
        "Can't believe how expensive {product} is. {brand} is just milking loyal customers now.",
        "Terrible experience with {product}. {brand} quality control has gone downhill badly.",
        "{product} update from {brand} broke half my apps. This is unacceptable!",
        "Returned my {product} after one week. {brand} is coasting on brand name alone.",
        "The {brand} repair service is a nightmare. Charged me a fortune to fix my {product}.",
        "{product} camera has serious issues in low light. {brand} overpromised and underdelivered.",
    ]
    sm_neutral = [
        "Just unboxed my {product}. Will share full thoughts after a week. Stay tuned! #{brand}",
        "Comparing {product} vs competitors before deciding. Anyone have thoughts?",
        "{brand} announced {product} updates. Interesting changes but nothing revolutionary.",
        "Anyone else notice {brand} changed the {product} design? Thoughts?",
        "My {product} arrived. Setup was straightforward. More updates coming soon.",
        "{brand} held an event today showcasing {product}. Specs look decent on paper.",
        "Using {product} for work. It does the job. Nothing more to add yet.",
        "Mixed feelings about {product}. Some things are great, others not so much.",
        "Ordered {product} last week. Looking forward to comparing it with my old device.",
        "{brand} released a software update for {product}. Installing now.",
    ]

    # ── News Article Templates ───────────────────────────────────────────
    news_positive = [
        "{brand} reports record quarterly revenue driven by strong {product} sales globally.",
        "Analysts upgrade {brand} stock as {product} demand exceeds all expectations this quarter.",
        "{brand}'s {product} wins Best Product of the Year award at Global Tech Summit 2024.",
        "Market share grows for {brand} as {product} dominates premium smartphone segment.",
        "{brand} innovation recognised: {product} sets new benchmark for consumer electronics.",
        "Consumer satisfaction survey ranks {brand}'s {product} highest in its category.",
    ]
    news_negative = [
        "{brand} faces antitrust investigation over App Store policies affecting {product} ecosystem.",
        "Supply chain issues delay {product} shipments as {brand} scrambles to meet demand.",
        "{brand} hit with class action lawsuit over {product} battery performance issues.",
        "Critics slam {brand} for removing features from new {product} without explanation.",
        "{brand} stock falls as {product} sales miss analyst expectations for second quarter.",
        "Privacy concerns raised over {brand}'s data collection practices on {product} devices.",
    ]
    news_neutral = [
        "{brand} announces {product} launch event scheduled for next month in Cupertino.",
        "Tech industry watches as {brand} prepares to unveil next generation {product}.",
        "{brand} updates developer guidelines ahead of new {product} software release.",
        "Analysts divided on {brand}'s strategy for {product} in emerging markets.",
        "{brand} partners with carriers to expand {product} availability in 15 new countries.",
        "{brand} CEO discusses {product} roadmap in annual shareholder meeting.",
    ]

    # ── Review Templates ─────────────────────────────────────────────────
    review_positive = [
        "5/5 stars. {product} is perfect. Build quality, performance, everything is top notch. Buy it!",
        "Best {product} I've ever used. {brand} has truly mastered the art of making great devices.",
        "Incredible value. {product} exceeded all my expectations. Fast shipping too. Highly recommended!",
        "Love everything about {product}. The design is sleek and performance is blazing fast. 5 stars.",
        "{product} is worth every cent. {brand} makes products that just work. No complaints at all.",
    ]
    review_negative = [
        "1/5 stars. {product} broke after 3 months. {brand} refused warranty. Waste of money.",
        "Very disappointed. {product} has serious bugs. {brand} support was useless. Avoid!",
        "Overpriced and underperforming. {product} is not worth the premium {brand} charges.",
        "2/5 stars. {product} has poor battery and overheats. Expected better from {brand}.",
        "Terrible! {product} stopped charging after 2 weeks. {brand} quality has declined badly.",
    ]
    review_neutral = [
        "3/5 stars. {product} is decent. Does what it says. Nothing exceptional from {brand}.",
        "Average device. {product} is fine for basic tasks. {brand} could do better at this price.",
        "Okay product. {product} works as expected. {brand} packaging was good. Neutral experience.",
        "3/5. {product} has pros and cons. {brand} fans will love it, others may not see the value.",
        "Mixed review. {product} is good in some areas, weak in others. Average overall.",
    ]

    platforms   = ["Twitter", "Instagram", "Reddit"]
    news_src    = ["TechCrunch", "The Verge", "CNET", "Wired", "Bloomberg Tech"]
    review_src  = ["App Store", "Amazon", "Best Buy", "G2", "Trustpilot"]
    base_date   = datetime(2024, 9, 1)

    records = []
    doc_id  = 1

    def make_record(source_type, source, sentiment_label, templates, product):
        nonlocal doc_id
        if sentiment_label == "positive":
            tmpl = random.choice(templates[0])
        elif sentiment_label == "negative":
            tmpl = random.choice(templates[1])
        else:
            tmpl = random.choice(templates[2])

        text = tmpl.format(brand=BRAND, product=product)
        days = random.randint(0, 119)
        ts   = base_date + timedelta(days=days, hours=random.randint(6, 23),
                                     minutes=random.randint(0, 59))
        likes    = random.randint(0, 800) if sentiment_label == "positive" else \
                   random.randint(0, 300) if sentiment_label == "negative" else \
                   random.randint(0, 150)
        shares   = random.randint(0, likes // 4 + 1)
        comments = random.randint(0, likes // 6 + 1)

        rec = {
            "doc_id"          : doc_id,
            "source_type"     : source_type,
            "source"          : source,
            "product"         : product,
            "text"            : text,
            "timestamp"       : ts,
            "likes"           : likes,
            "shares"          : shares,
            "comments"        : comments,
            "actual_sentiment": sentiment_label,
        }
        doc_id += 1
        return rec

    # Social media – 350 docs
    sm_templates = (sm_positive, sm_negative, sm_neutral)
    for _ in range(350):
        sl = random.choices(["positive","negative","neutral"], weights=[0.45,0.30,0.25])[0]
        records.append(make_record("social_media", random.choice(platforms),
                                   sl, sm_templates, random.choice(PRODUCTS)))

    # News – 200 docs
    news_templates = (news_positive, news_negative, news_neutral)
    for _ in range(200):
        sl = random.choices(["positive","negative","neutral"], weights=[0.40,0.35,0.25])[0]
        records.append(make_record("news", random.choice(news_src),
                                   sl, news_templates, random.choice(PRODUCTS)))

    # Reviews – 150 docs
    rev_templates = (review_positive, review_negative, review_neutral)
    for _ in range(150):
        sl = random.choices(["positive","negative","neutral"], weights=[0.50,0.30,0.20])[0]
        records.append(make_record("review", random.choice(review_src),
                                   sl, rev_templates, random.choice(PRODUCTS)))

    df = pd.DataFrame(records).sort_values("timestamp").reset_index(drop=True)
    print(f"[INFO] Collected {len(df)} documents | "
          f"Social: 350 | News: 200 | Reviews: 150\n")
    return df


# ===========================================================================
# MODULE 2 – TEXT PREPROCESSING
# ===========================================================================

STOPWORDS = {
    "i","me","my","we","our","you","your","he","she","it","they","them",
    "this","that","these","those","is","are","was","were","be","been",
    "being","have","has","had","do","does","did","will","would","could",
    "should","may","might","a","an","the","and","but","or","nor","for",
    "so","yet","at","by","in","of","on","to","up","as","if","with","from",
    "just","also","not","no","more","very","too","than","then","now","get",
    "got","can","its","s","t","re","ve","ll","d","m","about","after","all",
    "am","any","because","been","before","both","each","few","here","how",
    "into","most","other","out","over","own","same","some","such","there",
    "through","under","until","up","while","who","whom","why","when","where",
}


def preprocess_text(text: str) -> dict:
    """
    Clean and preprocess a single document.

    Steps:
      1. Lowercase
      2. Remove URLs, hashtags markers, mentions, special characters
      3. Tokenise by whitespace
      4. Remove stopwords and short tokens (len < 3)
      5. Compute basic text statistics

    Returns dict with: clean_text, tokens, token_count, unique_tokens
    """
    # Remove URLs
    text = re.sub(r"http\S+|www\S+", "", text)
    # Remove mentions and hashtags markers but keep word
    text = re.sub(r"[@#]", "", text)
    # Remove punctuation except apostrophes
    text = re.sub(r"[^\w\s']", " ", text)
    # Lowercase
    text = text.lower()
    # Tokenise
    tokens = text.split()
    # Filter stopwords and short tokens
    tokens = [t for t in tokens if t not in STOPWORDS and len(t) >= 3]
    # Remove purely numeric tokens
    tokens = [t for t in tokens if not t.isdigit()]

    return {
        "clean_text"   : " ".join(tokens),
        "tokens"       : tokens,
        "token_count"  : len(tokens),
        "unique_tokens": len(set(tokens)),
    }


def preprocess_corpus(df: pd.DataFrame) -> pd.DataFrame:
    """Apply preprocessing to all documents in the corpus."""
    print("[MODULE 2] Preprocessing text corpus...")
    results = df["text"].apply(preprocess_text)
    df["clean_text"]    = results.apply(lambda x: x["clean_text"])
    df["tokens"]        = results.apply(lambda x: x["tokens"])
    df["token_count"]   = results.apply(lambda x: x["token_count"])
    df["unique_tokens"] = results.apply(lambda x: x["unique_tokens"])
    print(f"[INFO] Preprocessing complete. Avg tokens/doc: "
          f"{df['token_count'].mean():.1f}\n")
    return df


# ===========================================================================
# MODULE 3 – FEATURE EXTRACTION (TF-IDF Style Keyword Scoring)
# ===========================================================================

def compute_tfidf(df: pd.DataFrame, top_n: int = 20) -> dict:
    """
    Compute TF-IDF scores for keywords across the corpus.

    TF  = term frequency within a document
    IDF = log(N / df_t) where N = total docs, df_t = docs containing term

    Returns:
        global_tfidf : Counter of top keywords by average TF-IDF score
        per_source   : dict of top keywords per source_type
    """
    print("[MODULE 3] Computing TF-IDF keyword scores...")
    N = len(df)
    # Document frequency
    df_counts = Counter()
    for tokens in df["tokens"]:
        for tok in set(tokens):
            df_counts[tok] += 1

    # Average TF-IDF per term
    tfidf_scores = defaultdict(float)
    for tokens in df["tokens"]:
        tf = Counter(tokens)
        total = len(tokens) if len(tokens) > 0 else 1
        for term, count in tf.items():
            tf_score  = count / total
            idf_score = math.log(N / (df_counts[term] + 1))
            tfidf_scores[term] += tf_score * idf_score

    # Average over documents
    for term in tfidf_scores:
        tfidf_scores[term] /= N

    global_top = Counter(tfidf_scores).most_common(top_n)

    # Per source type
    per_source = {}
    for src in df["source_type"].unique():
        sub    = df[df["source_type"] == src]
        s_n    = len(sub)
        s_df   = Counter()
        for tokens in sub["tokens"]:
            for tok in set(tokens):
                s_df[tok] += 1
        s_tfidf = defaultdict(float)
        for tokens in sub["tokens"]:
            tf = Counter(tokens)
            total = len(tokens) if len(tokens) > 0 else 1
            for term, count in tf.items():
                s_tfidf[term] += (count / total) * math.log(s_n / (s_df[term] + 1))
        per_source[src] = Counter(s_tfidf).most_common(10)

    print(f"[INFO] TF-IDF complete. Top keyword: '{global_top[0][0]}' "
          f"(score={global_top[0][1]:.5f})\n")
    return {"global_top": global_top, "per_source": per_source}


# ===========================================================================
# MODULE 4 – NAMED ENTITY RECOGNITION (Rule-based)
# ===========================================================================

BRAND_ENTITIES = {
    "apple", "iphone", "macbook", "ipad", "airpods", "imac",
    "ios", "macos", "appletv", "homepod", "vision", "siri",
    "tim cook", "cupertino", "app store",
}
COMPETITOR_ENTITIES = {
    "samsung", "google", "microsoft", "sony", "android",
    "pixel", "galaxy", "surface", "oneplus", "huawei",
}
PERSON_ENTITIES = {
    "tim cook", "elon musk", "sundar pichai", "mark zuckerberg",
    "satya nadella", "analyst", "ceo", "spokesperson",
}
LOCATION_ENTITIES = {
    "cupertino", "california", "usa", "china", "india",
    "europe", "asia", "global", "worldwide",
}


def extract_entities(text: str) -> dict:
    """
    Rule-based Named Entity Recognition.
    Identifies brand mentions, competitors, persons, and locations.
    """
    text_lower = text.lower()
    entities = {
        "brand_mentions"     : [],
        "competitor_mentions": [],
        "person_mentions"    : [],
        "location_mentions"  : [],
    }
    for ent in BRAND_ENTITIES:
        if ent in text_lower:
            entities["brand_mentions"].append(ent)
    for ent in COMPETITOR_ENTITIES:
        if ent in text_lower:
            entities["competitor_mentions"].append(ent)
    for ent in PERSON_ENTITIES:
        if ent in text_lower:
            entities["person_mentions"].append(ent)
    for ent in LOCATION_ENTITIES:
        if ent in text_lower:
            entities["location_mentions"].append(ent)
    return entities


def run_ner(df: pd.DataFrame) -> pd.DataFrame:
    """Apply NER to all documents."""
    print("[MODULE 4] Running Named Entity Recognition...")
    ner_results = df["text"].apply(extract_entities)
    df["brand_mentions"]      = ner_results.apply(lambda x: x["brand_mentions"])
    df["competitor_mentions"] = ner_results.apply(lambda x: x["competitor_mentions"])
    df["person_mentions"]     = ner_results.apply(lambda x: x["person_mentions"])
    df["location_mentions"]   = ner_results.apply(lambda x: x["location_mentions"])
    df["has_competitor"]      = df["competitor_mentions"].apply(lambda x: len(x) > 0)
    total_brand = df["brand_mentions"].apply(len).sum()
    total_comp  = df["competitor_mentions"].apply(len).sum()
    print(f"[INFO] NER complete. Brand mentions: {total_brand} | "
          f"Competitor mentions: {total_comp}\n")
    return df


# ===========================================================================
# MODULE 5 – TOPIC MODELLING (Keyword Clustering)
# ===========================================================================

TOPIC_KEYWORDS = {
    "Product Quality"     : ["quality","performance","build","design","screen","display",
                              "camera","battery","speed","processor","feature"],
    "Pricing & Value"     : ["price","expensive","cheap","cost","value","worth","afford",
                              "premium","overpriced","budget","deal"],
    "Customer Service"    : ["service","support","warranty","repair","return","refund",
                              "help","response","staff","experience","store"],
    "Software & Updates"  : ["update","software","ios","bug","fix","app","crash","install",
                              "version","macos","system","feature"],
    "Competition"         : ["samsung","android","google","competitor","switch","compare",
                              "alternative","vs","pixel","galaxy","microsoft"],
    "Brand Reputation"    : ["brand","trust","loyal","reputation","image","marketing",
                              "launch","event","announcement","release","stock"],
}


def assign_topic(tokens: list) -> str:
    """
    Assign the most relevant topic to a document based on keyword overlap.
    Returns the topic with the highest keyword match count.
    """
    token_set = set(tokens)
    scores = {}
    for topic, keywords in TOPIC_KEYWORDS.items():
        scores[topic] = len(token_set.intersection(set(keywords)))
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "General"


def run_topic_modelling(df: pd.DataFrame) -> pd.DataFrame:
    """Assign topics to all documents."""
    print("[MODULE 5] Running topic modelling...")
    df["topic"] = df["tokens"].apply(assign_topic)
    topic_dist  = df["topic"].value_counts()
    print(f"[INFO] Topics assigned. Top topic: '{topic_dist.index[0]}' "
          f"({topic_dist.iloc[0]} docs)\n")
    return df


# ===========================================================================
# MODULE 6 – SENTIMENT ANALYSIS ENGINE
# ===========================================================================

POSITIVE_WORDS = {
    "love": 3.0, "excellent": 3.0, "outstanding": 3.0, "amazing": 3.0,
    "fantastic": 2.8, "incredible": 2.8, "best": 2.5, "wonderful": 2.5,
    "awesome": 2.5, "brilliant": 2.5, "perfect": 2.5, "great": 2.2,
    "superb": 2.2, "recommend": 2.0, "impressed": 2.0, "happy": 2.0,
    "pleased": 1.8, "satisfied": 1.8, "good": 1.5, "nice": 1.5,
    "smooth": 1.5, "fast": 1.3, "reliable": 1.5, "quality": 1.3,
    "innovative": 2.0, "seamless": 1.8, "sleek": 1.5, "stunning": 2.2,
    "record": 1.5, "dominates": 1.5, "wins": 1.8, "grows": 1.3,
    "upgrade": 1.3, "worth": 1.5, "top": 1.5, "gold": 1.5,
}

NEGATIVE_WORDS = {
    "terrible": 3.0, "awful": 3.0, "horrible": 3.0, "worst": 3.0,
    "disappointed": 2.5, "disappointing": 2.5, "overpriced": 2.5,
    "overheats": 2.5, "broken": 2.5, "defective": 2.5, "useless": 2.5,
    "waste": 2.5, "frustrated": 2.2, "avoid": 2.2, "poor": 2.0,
    "bad": 2.0, "damaged": 2.0, "refused": 1.8, "lawsuit": 2.0,
    "investigation": 1.8, "delay": 1.5, "falls": 1.5, "miss": 1.5,
    "concerns": 1.5, "issues": 1.5, "bugs": 2.0, "crash": 2.0,
    "declined": 1.8, "nightmare": 2.8, "ridiculous": 2.5, "terrible": 3.0,
}

NEGATIONS   = {"not","no","never","cannot","can't","won't","isn't","wasn't",
               "doesn't","didn't","don't","hardly","barely"}
INTENSIFIERS = {"very":1.3,"extremely":1.5,"absolutely":1.4,"totally":1.3,
                "incredibly":1.5,"really":1.2,"so":1.2,"super":1.3,
                "deeply":1.3,"highly":1.3,"truly":1.2,"seriously":1.3}


def compute_sentiment_score(text: str) -> float:
    """Compute compound sentiment score in range (-1, +1) using VADER-style lexicon."""
    tokens   = re.findall(r"[a-z'-]+", text.lower())
    raw      = 0.0
    neg_win  = 0
    for idx, tok in enumerate(tokens):
        if tok in NEGATIONS:
            neg_win = 3
            continue
        score = 0.0
        if tok in POSITIVE_WORDS:
            score = POSITIVE_WORDS[tok]
        elif tok in NEGATIVE_WORDS:
            score = -NEGATIVE_WORDS[tok]
        if score != 0.0:
            if idx > 0 and tokens[idx-1] in INTENSIFIERS:
                score *= INTENSIFIERS[tokens[idx-1]]
            if neg_win > 0:
                score *= -0.7
        raw += score
        if neg_win > 0:
            neg_win -= 1
    return round(math.tanh(raw / 4), 4)


def classify_sentiment(score: float) -> str:
    if score >= 0.05:
        return "positive"
    elif score <= -0.05:
        return "negative"
    return "neutral"


def run_sentiment_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Apply sentiment analysis to all documents."""
    print("[MODULE 6] Running sentiment analysis...")
    df["compound_score"]      = df["text"].apply(compute_sentiment_score)
    df["predicted_sentiment"] = df["compound_score"].apply(classify_sentiment)
    df["confidence"]          = df["compound_score"].abs()
    acc = (df["predicted_sentiment"] == df["actual_sentiment"]).mean() * 100
    print(f"[INFO] Sentiment analysis complete. Overall accuracy: {acc:.1f}%\n")
    return df


# ===========================================================================
# MODULE 7 – TREND ANALYSIS
# ===========================================================================

def compute_trends(df: pd.DataFrame) -> dict:
    """
    Compute sentiment trends over time at daily and weekly granularity.
    Also computes brand mention volume trends.
    """
    print("[MODULE 7] Computing trend analysis...")
    df2 = df.copy()
    df2["date"] = pd.to_datetime(df2["timestamp"]).dt.date
    df2["week"] = pd.to_datetime(df2["timestamp"]).dt.isocalendar().week

    # Daily sentiment counts
    daily = (df2.groupby(["date","predicted_sentiment"])
               .size().unstack(fill_value=0).sort_index())
    for col in ["positive","negative","neutral"]:
        if col not in daily.columns:
            daily[col] = 0

    # Weekly sentiment counts
    weekly = (df2.groupby(["week","predicted_sentiment"])
                .size().unstack(fill_value=0).sort_index())
    for col in ["positive","negative","neutral"]:
        if col not in weekly.columns:
            weekly[col] = 0

    # Sentiment ratio over time (rolling 7-day)
    daily_smooth = daily.rolling(7, min_periods=1).mean()

    # Volume by source per week
    source_weekly = (df2.groupby(["week","source_type"])
                       .size().unstack(fill_value=0).sort_index())

    print("[INFO] Trend analysis complete.\n")
    return {
        "daily"         : daily,
        "weekly"        : weekly,
        "daily_smooth"  : daily_smooth,
        "source_weekly" : source_weekly,
    }


# ===========================================================================
# ANALYTICS & INSIGHTS
# ===========================================================================

def compute_analytics(df: pd.DataFrame) -> dict:
    """Compute comprehensive analytics across all dimensions."""
    total    = len(df)
    pos      = (df["predicted_sentiment"]=="positive").sum()
    neg      = (df["predicted_sentiment"]=="negative").sum()
    neu      = (df["predicted_sentiment"]=="neutral").sum()
    avg_sc   = df["compound_score"].mean()

    # By source type
    src_sent = (df.groupby(["source_type","predicted_sentiment"])
                  .size().unstack(fill_value=0))

    # By product
    prod_sent = df.groupby("product")["compound_score"].mean().sort_values(ascending=False)

    # By topic
    topic_sent = (df.groupby(["topic","predicted_sentiment"])
                    .size().unstack(fill_value=0))

    # Engagement
    eng = df.groupby("predicted_sentiment")[["likes","shares","comments"]].mean().round(1)

    # Competitor mentions
    comp_docs = df[df["has_competitor"]==True]
    comp_sent = comp_docs["predicted_sentiment"].value_counts()

    # Top keywords overall
    all_tokens = []
    for toks in df["tokens"]:
        all_tokens.extend(toks)
    top_words = Counter(all_tokens).most_common(20)

    return {
        "total"        : total,
        "positive"     : int(pos),
        "negative"     : int(neg),
        "neutral"      : int(neu),
        "pos_pct"      : round(pos/total*100,1),
        "neg_pct"      : round(neg/total*100,1),
        "neu_pct"      : round(neu/total*100,1),
        "avg_score"    : round(avg_sc,4),
        "src_sent"     : src_sent,
        "prod_sent"    : prod_sent,
        "topic_sent"   : topic_sent,
        "engagement"   : eng,
        "comp_docs"    : len(comp_docs),
        "comp_sent"    : comp_sent,
        "top_words"    : top_words,
    }


def print_analytics(analytics: dict) -> None:
    """Print formatted analytics report to console."""
    div = "=" * 65
    print(div)
    print(f"  BRAND MONITORING REPORT – {BRAND} Inc.")
    print(div)
    print(f"  Total Documents Analysed : {analytics['total']}")
    print(f"  Positive                 : {analytics['positive']} ({analytics['pos_pct']}%)")
    print(f"  Negative                 : {analytics['negative']} ({analytics['neg_pct']}%)")
    print(f"  Neutral                  : {analytics['neutral']}  ({analytics['neu_pct']}%)")
    print(f"  Avg Compound Score       : {analytics['avg_score']}")
    print(f"  Competitor Mentions      : {analytics['comp_docs']} documents")
    print(div)
    print("\n  Sentiment by Source Type:")
    print(analytics["src_sent"].to_string())
    print("\n  Top 5 Products by Avg Sentiment Score:")
    print(analytics["prod_sent"].head(5).to_string())
    print("\n  Engagement by Sentiment:")
    print(analytics["engagement"].to_string())
    print(div)


def print_insights(analytics: dict, df: pd.DataFrame) -> None:
    """Generate and print 12 business insights."""
    div = "─" * 65
    print(f"\n{div}")
    print(f"  12 KEY BUSINESS INSIGHTS – {BRAND} Brand Monitoring")
    print(div)

    prod_sent = analytics["prod_sent"]
    eng       = analytics["engagement"]

    print(f"  1.  Overall brand sentiment is {analytics['pos_pct']}% positive — "
          f"{'healthy' if analytics['pos_pct'] > 40 else 'concerning'}.")
    print(f"  2.  {analytics['negative']} negative documents ({analytics['neg_pct']}%) "
          f"require immediate brand response strategy.")
    print(f"  3.  Best-received product: '{prod_sent.index[0]}' "
          f"(avg score: {prod_sent.iloc[0]:.3f}).")
    print(f"  4.  Worst-received product: '{prod_sent.index[-1]}' "
          f"(avg score: {prod_sent.iloc[-1]:.3f}) — needs urgent attention.")
    print(f"  5.  Positive content drives {eng.loc['positive','likes']:.0f} avg likes "
          f"vs {eng.loc['negative','likes']:.0f} for negative — promote positive UGC.")

    # Topic with most negative
    ts = analytics["topic_sent"]
    if "negative" in ts.columns:
        worst_topic = ts["negative"].idxmax()
        print(f"  6.  '{worst_topic}' is the most negatively discussed topic — "
              f"address this in PR strategy.")

    # Source with highest negative ratio
    ss = analytics["src_sent"]
    if "negative" in ss.columns and ss.sum(axis=1).min() > 0:
        neg_ratio = ss["negative"] / ss.sum(axis=1)
        worst_src = neg_ratio.idxmax()
        print(f"  7.  '{worst_src}' has the highest negative ratio "
              f"({neg_ratio.max()*100:.1f}%) — monitor this channel closely.")

    print(f"  8.  {analytics['comp_docs']} documents mention competitors — "
          f"competitive intelligence opportunity.")

    # Most discussed product
    top_prod = df["product"].value_counts().index[0]
    top_cnt  = df["product"].value_counts().iloc[0]
    print(f"  9.  '{top_prod}' is the most discussed product "
          f"({top_cnt} docs) — maximise positive coverage.")

    # Avg score interpretation
    score = analytics["avg_score"]
    print(f"  10. Avg compound score of {score:.4f} indicates a "
          f"{'slightly positive' if score > 0 else 'slightly negative'} brand perception.")

    # Review vs social media sentiment
    if "review" in ss.index and "social_media" in ss.index:
        rev_pos = ss.loc["review","positive"] / ss.loc["review"].sum() * 100 if "positive" in ss.columns else 0
        sm_pos  = ss.loc["social_media","positive"] / ss.loc["social_media"].sum() * 100 if "positive" in ss.columns else 0
        print(f"  11. Reviews ({rev_pos:.1f}% positive) vs Social Media ({sm_pos:.1f}% positive) "
              f"— {'reviews more positive' if rev_pos > sm_pos else 'social media more positive'}.")

    print(f"  12. Recommend weekly brand health score tracking and automated "
          f"negative alert system for real-time monitoring.")
    print(div)


def print_recommendations(analytics: dict) -> None:
    """Print actionable business recommendations."""
    div = "─" * 65
    print(f"\n{div}")
    print(f"  BUSINESS RECOMMENDATIONS")
    print(div)
    recs = [
        ("Immediate", f"Address negative reviews about '{analytics['prod_sent'].index[-1]}' "
         "through product updates and proactive customer outreach."),
        ("Short-term", "Launch positive UGC campaign leveraging satisfied customers — "
         "positive posts drive 2x more engagement."),
        ("Short-term", "Set up real-time alerts for competitor mentions to track "
         "brand switching patterns."),
        ("Medium-term", "Invest in improving the most negatively discussed topic "
         "identified in topic modelling."),
        ("Medium-term", "Strengthen presence on the platform with highest negative ratio "
         "through better community management."),
        ("Long-term", "Build a real-time brand monitoring dashboard connected to live "
         "social media APIs for continuous tracking."),
    ]
    for priority, rec in recs:
        print(f"  [{priority}] {rec}")
    print(div)


# ===========================================================================
# DASHBOARD – 12-PANEL VISUALISATION
# ===========================================================================

def build_dashboard(df: pd.DataFrame, analytics: dict,
                    trends: dict, tfidf: dict) -> None:
    """Build and save a 12-panel analytics dashboard."""
    print("\n[DASHBOARD] Building 12-panel visualisation dashboard...")

    fig = plt.figure(figsize=(24, 30))
    fig.suptitle(
        f"IHC – SMT Module 7: Integrated Brand Monitoring Dashboard\n"
        f"{BRAND} Inc. | 700 Documents | Social Media + News + Reviews | April 2026",
        fontsize=16, fontweight="bold", y=0.98
    )

    gs = gridspec.GridSpec(4, 3, figure=fig, hspace=0.5, wspace=0.38)

    # ── Row 1 ──────────────────────────────────────────────────────────
    ax1 = fig.add_subplot(gs[0, 0])   # Overall sentiment bar
    ax2 = fig.add_subplot(gs[0, 1])   # Sentiment pie
    ax3 = fig.add_subplot(gs[0, 2])   # Source type breakdown

    # ── Row 2 ──────────────────────────────────────────────────────────
    ax4 = fig.add_subplot(gs[1, 0])   # Sentiment trend over time
    ax5 = fig.add_subplot(gs[1, 1])   # Product sentiment scores
    ax6 = fig.add_subplot(gs[1, 2])   # Topic distribution

    # ── Row 3 ──────────────────────────────────────────────────────────
    ax7 = fig.add_subplot(gs[2, 0])   # Engagement by sentiment
    ax8 = fig.add_subplot(gs[2, 1])   # Compound score histogram
    ax9 = fig.add_subplot(gs[2, 2])   # Top TF-IDF keywords

    # ── Row 4 ──────────────────────────────────────────────────────────
    ax10 = fig.add_subplot(gs[3, 0])  # Weekly volume by source
    ax11 = fig.add_subplot(gs[3, 1])  # Topic sentiment heatmap
    ax12 = fig.add_subplot(gs[3, 2])  # Competitor mention analysis

    # ── Chart 1: Overall Sentiment Distribution ─────────────────────
    counts = [analytics["positive"], analytics["negative"], analytics["neutral"]]
    labels = ["Positive", "Negative", "Neutral"]
    cols   = [COLORS["positive"], COLORS["negative"], COLORS["neutral"]]
    bars   = ax1.bar(labels, counts, color=cols, width=0.5, edgecolor="white")
    for bar, val in zip(bars, counts):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height()+5,
                 str(val), ha="center", fontweight="bold", fontsize=10)
    ax1.set_title("Overall Sentiment Distribution", fontweight="bold", fontsize=12)
    ax1.set_ylabel("Document Count")

    # ── Chart 2: Sentiment Pie ──────────────────────────────────────
    ax2.pie(counts, labels=labels, colors=cols, autopct="%1.1f%%",
            startangle=90, wedgeprops=dict(edgecolor="white", linewidth=2),
            pctdistance=0.80)
    ax2.set_title("Sentiment Share (%)", fontweight="bold", fontsize=12)

    # ── Chart 3: Source Type Breakdown ─────────────────────────────
    src_data = analytics["src_sent"].reindex(
        columns=["positive","negative","neutral"], fill_value=0)
    bottom = pd.Series([0]*len(src_data), index=src_data.index)
    for sent, color in zip(["positive","negative","neutral"], cols):
        if sent in src_data.columns:
            ax3.bar(src_data.index, src_data[sent], bottom=bottom,
                    color=color, label=sent.capitalize(), edgecolor="white")
            bottom += src_data[sent]
    ax3.set_title("Sentiment by Source Type", fontweight="bold", fontsize=12)
    ax3.set_ylabel("Document Count")
    ax3.legend(fontsize=8)
    ax3.tick_params(axis="x", rotation=10)

    # ── Chart 4: Sentiment Trend Over Time ─────────────────────────
    smooth = trends["daily_smooth"]
    for sent, color in zip(["positive","negative","neutral"], cols):
        if sent in smooth.columns:
            ax4.plot(smooth.index, smooth[sent], color=color,
                     label=sent.capitalize(), linewidth=2.5, marker="o", markersize=2)
    ax4.set_title("Sentiment Trend (7-day Rolling Avg)", fontweight="bold", fontsize=12)
    ax4.set_xlabel("Date")
    ax4.set_ylabel("Doc Count (smoothed)")
    ax4.legend(fontsize=8)
    ax4.tick_params(axis="x", rotation=30)

    # ── Chart 5: Product Sentiment Scores ──────────────────────────
    prod = analytics["prod_sent"]
    bar_colors = [COLORS["positive"] if v > 0 else COLORS["negative"] for v in prod.values]
    ax5.barh(prod.index[::-1], prod.values[::-1], color=bar_colors[::-1], edgecolor="white")
    ax5.axvline(0, color="black", linewidth=0.8)
    ax5.set_title("Avg Sentiment Score by Product", fontweight="bold", fontsize=12)
    ax5.set_xlabel("Avg Compound Score")
    ax5.tick_params(axis="y", labelsize=8)

    # ── Chart 6: Topic Distribution ────────────────────────────────
    topic_counts = df["topic"].value_counts()
    ax6.barh(topic_counts.index[::-1], topic_counts.values[::-1],
             color=COLORS["brand"], edgecolor="white")
    ax6.set_title("Document Distribution by Topic", fontweight="bold", fontsize=12)
    ax6.set_xlabel("Document Count")
    ax6.tick_params(axis="y", labelsize=8)

    # ── Chart 7: Engagement by Sentiment ───────────────────────────
    eng = analytics["engagement"]
    x   = range(len(eng))
    w   = 0.25
    for i, (metric, color) in enumerate(zip(
            ["likes","shares","comments"], ["#3498DB","#E67E22","#9B59B6"])):
        offset = [xi + (i-1)*w for xi in x]
        ax7.bar(offset, eng[metric], width=w, label=metric.capitalize(),
                color=color, edgecolor="white")
    ax7.set_xticks(list(x))
    ax7.set_xticklabels(["Positive","Negative","Neutral"])
    ax7.set_title("Avg Engagement by Sentiment", fontweight="bold", fontsize=12)
    ax7.set_ylabel("Average Count")
    ax7.legend(fontsize=8)

    # ── Chart 8: Compound Score Histogram ──────────────────────────
    ax8.hist(df["compound_score"], bins=35, color="#5D6D7E", edgecolor="white", alpha=0.85)
    ax8.axvline(0.05,  color=COLORS["positive"], linestyle="--", linewidth=1.5, label="+0.05 threshold")
    ax8.axvline(-0.05, color=COLORS["negative"], linestyle="--", linewidth=1.5, label="-0.05 threshold")
    ax8.axvline(df["compound_score"].mean(), color=COLORS["accent"],
                linewidth=2, label=f"Mean ({df['compound_score'].mean():.3f})")
    ax8.set_title("Compound Sentiment Score Distribution", fontweight="bold", fontsize=12)
    ax8.set_xlabel("Compound Score")
    ax8.set_ylabel("Frequency")
    ax8.legend(fontsize=7)

    # ── Chart 9: Top TF-IDF Keywords ───────────────────────────────
    kw_items = tfidf["global_top"][:12]
    kw_words, kw_scores = zip(*kw_items)
    ax9.barh(kw_words[::-1], kw_scores[::-1], color=COLORS["brand"], edgecolor="white")
    ax9.set_title("Top 12 Keywords (TF-IDF)", fontweight="bold", fontsize=12)
    ax9.set_xlabel("TF-IDF Score")
    ax9.tick_params(axis="y", labelsize=8)

    # ── Chart 10: Weekly Volume by Source ──────────────────────────
    src_wk = trends["source_weekly"]
    src_palette = {"social_media": "#3498DB", "news": "#E67E22", "review": "#2ECC71"}
    bottom_wk = pd.Series([0]*len(src_wk), index=src_wk.index)
    for col in src_wk.columns:
        color = src_palette.get(col, "#95A5A6")
        ax10.bar(src_wk.index, src_wk[col], bottom=bottom_wk,
                 color=color, label=col.replace("_"," ").title(), edgecolor="white")
        bottom_wk += src_wk[col]
    ax10.set_title("Weekly Document Volume by Source", fontweight="bold", fontsize=12)
    ax10.set_xlabel("Week Number")
    ax10.set_ylabel("Document Count")
    ax10.legend(fontsize=8)

    # ── Chart 11: Topic × Sentiment Heatmap ────────────────────────
    ts = analytics["topic_sent"].reindex(
        columns=["positive","negative","neutral"], fill_value=0)
    sns.heatmap(ts, annot=True, fmt="d", cmap="RdYlGn",
                ax=ax11, linewidths=0.5, cbar_kws={"shrink": 0.8})
    ax11.set_title("Topic × Sentiment Heatmap", fontweight="bold", fontsize=12)
    ax11.tick_params(axis="y", rotation=0, labelsize=7)
    ax11.tick_params(axis="x", rotation=15)

    # ── Chart 12: Competitor Mention Analysis ──────────────────────
    comp_df  = df[df["has_competitor"]==True]
    comp_src = comp_df["predicted_sentiment"].value_counts()
    comp_cols = [COLORS.get(s, "#95A5A6") for s in comp_src.index]
    ax12.bar(comp_src.index, comp_src.values, color=comp_cols, edgecolor="white", width=0.5)
    ax12.set_title("Sentiment in Competitor-Mention Docs", fontweight="bold", fontsize=12)
    ax12.set_ylabel("Document Count")
    ax12.set_xlabel("Sentiment")

    out_path = "smt_module7_dashboard.png"
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    print(f"[INFO] Dashboard saved → {out_path}\n")
    plt.close()


# ===========================================================================
# SAVE OUTPUTS
# ===========================================================================

def save_outputs(df: pd.DataFrame, analytics: dict) -> None:
    """Save processed dataset and analytics summary to files."""
    cols = ["doc_id","source_type","source","product","text","timestamp",
            "likes","shares","comments","clean_text","token_count",
            "compound_score","predicted_sentiment","actual_sentiment","topic"]
    df[cols].to_csv("smt_module7_full_results.csv", index=False)

    # Save analytics summary as JSON
    summary = {
        "brand"       : BRAND,
        "total_docs"  : analytics["total"],
        "positive_pct": analytics["pos_pct"],
        "negative_pct": analytics["neg_pct"],
        "neutral_pct" : analytics["neu_pct"],
        "avg_score"   : analytics["avg_score"],
        "comp_mentions": analytics["comp_docs"],
        "top_product" : analytics["prod_sent"].index[0],
        "worst_product": analytics["prod_sent"].index[-1],
    }
    with open("smt_module7_summary.json", "w") as f:
        json.dump(summary, f, indent=2)

    print("[INFO] Results saved → smt_module7_full_results.csv")
    print("[INFO] Summary saved → smt_module7_summary.json")


# ===========================================================================
# MAIN PIPELINE
# ===========================================================================

def main():
    print("=" * 65)
    print(f"  SMT Module 7 – Integrated Brand Monitoring Pipeline")
    print(f"  Brand: {BRAND} Inc.")
    print("=" * 65 + "\n")

    # Stage 1 – Data Collection
    df = collect_data(n_total=700)

    # Stage 2 – Text Preprocessing
    df = preprocess_corpus(df)

    # Stage 3 – Feature Extraction (TF-IDF)
    tfidf = compute_tfidf(df)

    # Stage 4 – Named Entity Recognition
    df = run_ner(df)

    # Stage 5 – Topic Modelling
    df = run_topic_modelling(df)

    # Stage 6 – Sentiment Analysis
    df = run_sentiment_analysis(df)

    # Stage 7 – Trend Analysis
    trends = compute_trends(df)

    # Stage 8 – Analytics & Insights
    analytics = compute_analytics(df)
    print_analytics(analytics)
    print_insights(analytics, df)
    print_recommendations(analytics)

    # Stage 9 – Dashboard
    build_dashboard(df, analytics, trends, tfidf)

    # Stage 10 – Save Outputs
    save_outputs(df, analytics)

    print("\n" + "=" * 65)
    print("  PIPELINE COMPLETE!")
    print("  Files generated:")
    print("    smt_module7_dashboard.png")
    print("    smt_module7_full_results.csv")
    print("    smt_module7_summary.json")
    print("=" * 65)


if __name__ == "__main__":
    main()
