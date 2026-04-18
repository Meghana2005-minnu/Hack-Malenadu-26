"""
analyzer.py  —  All 3 Analysis Layers
======================================

LAYER 1 — Data Ingestion & Preprocessing
  - Accept CSV / JSON
  - Clean noisy text (emojis, typos, run-on sentences, mixed languages)
  - Detect & flag bot reviews (repetition patterns)
  - Near-duplicate clustering (85% similarity threshold)
  - Language detection (English / Hindi / Kannada / Tamil)

LAYER 2 — Granular Sentiment & Feature Extraction
  - Overall sentiment (POSITIVE / NEGATIVE) with confidence score
  - Feature-level sentiment for 10 product attributes
  - Sarcasm flagging → kept in separate "human review" bucket
  - Language-aware: multilingual keywords for Hindi/Kannada/Tamil

LAYER 3 — Trend Detection
  - Batch comparison: recent 50 vs previous 50 reviews
  - Emerging issue / praise alerts with % delta
  - Systemic vs isolated classification (3+ reviewers = systemic)
  - Anomaly detection: sudden negative spike on a previously good feature
"""

import re
import warnings
from collections import defaultdict
from difflib import SequenceMatcher

import pandas as pd
from transformers import pipeline

warnings.filterwarnings("ignore")

# ────────────────────────────────────────────────────────────────────────────────
# MODEL LOADING
# ────────────────────────────────────────────────────────────────────────────────

print("Loading multilingual sentiment model…")
_SENTIMENT = pipeline(
    "sentiment-analysis",
    model="lxyuan/distilbert-base-multilingual-cased-sentiments-student",
    truncation=True,
    max_length=512,
    top_k=None,          # returns both POSITIVE and NEGATIVE with scores
)
print("Model loaded ✓")

# ────────────────────────────────────────────────────────────────────────────────
# LAYER 1 — PREPROCESSING
# ────────────────────────────────────────────────────────────────────────────────

EMOJI_MAP = {
    "😊": " positive ", "😍": " positive ", "👍": " positive ",
    "😤": " negative ", "😡": " negative ", "👎": " negative ",
    "😐": " neutral ",
}

def clean_text(text: str) -> str:
    text = str(text).strip()
    for emoji, word in EMOJI_MAP.items():
        text = text.replace(emoji, word)
    text = re.sub(r"[^\w\s\u0900-\u097F\u0C80-\u0CFF\u0B80-\u0BFF.,!?'-]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def detect_language(text: str) -> str:
    """Simple unicode-range based language detector."""
    devanagari = len(re.findall(r'[\u0900-\u097F]', text))
    kannada    = len(re.findall(r'[\u0C80-\u0CFF]', text))
    tamil      = len(re.findall(r'[\u0B80-\u0BFF]', text))
    total = devanagari + kannada + tamil
    if total < 3:
        return "English"
    if devanagari >= kannada and devanagari >= tamil:
        return "Hindi"
    if kannada >= tamil:
        return "Kannada"
    return "Tamil"

def is_bot(text: str) -> bool:
    words = text.lower().split()
    if len(words) < 4:
        return True
    freq = defaultdict(int)
    for w in words:
        freq[w] += 1
    if max(freq.values()) / len(words) > 0.35:
        return True
    for n in [2, 3]:
        grams = [" ".join(words[i:i+n]) for i in range(len(words)-n+1)]
        for g in grams:
            if grams.count(g) >= 3:
                return True
    return False

def is_duplicate(texts: list[str], idx: int, threshold=0.85) -> bool:
    """Check if text[idx] is near-duplicate of any earlier text."""
    for j in range(idx):
        if SequenceMatcher(None, texts[j].lower(), texts[idx].lower()).ratio() >= threshold:
            return True
    return False

# ────────────────────────────────────────────────────────────────────────────────
# LAYER 2 — SENTIMENT & FEATURES
# ────────────────────────────────────────────────────────────────────────────────

# Feature keywords in all 4 languages
FEATURES = {
    "battery life": {
        "en": ["battery","charge","charging","backup","hours","power"],
        "hi": ["बैटरी","चार्ज","बैकअप","घंटे"],
        "kn": ["ಬ್ಯಾಟರಿ","ಚಾರ್ಜ್","ಗಂಟೆ"],
        "ta": ["பேட்டரி","சார்ஜ்","மணி"],
    },
    "sound quality": {
        "en": ["sound","audio","bass","treble","noise cancel","crystal","music","volume"],
        "hi": ["साउंड","ऑडियो","आवाज़","बास","म्यूजिक"],
        "kn": ["ಶಬ್ದ","ಆಡಿಯೋ","ಸಂಗೀತ","ಬಾಸ್"],
        "ta": ["ஒலி","ஆடியோ","இசை","பாஸ்"],
    },
    "packaging": {
        "en": ["packag","box","carton","seal","wrap","foam","deliver","packing"],
        "hi": ["पैकेजिंग","डब्बा","बॉक्स","सील","पैकिंग"],
        "kn": ["ಪ್ಯಾಕೇಜಿಂಗ್","ಡಬ್ಬ","ಬಾಕ್ಸ್","ಸೀಲ್","ಪ್ಯಾಕಿಂಗ್"],
        "ta": ["பேக்கேஜிங்","பெட்டி","சீல்","பேக்கிங்"],
    },
    "delivery speed": {
        "en": ["deliver","shipping","arrived","dispatch","days","fast","slow","late"],
        "hi": ["डिलीवरी","शिपिंग","पहुंचा","दिन"],
        "kn": ["ಡೆಲಿವರಿ","ಶಿಪ್ಪಿಂಗ್","ದಿನ"],
        "ta": ["டெலிவரி","கப்பல்","நாட்கள்"],
    },
    "build quality": {
        "en": ["build","durable","durability","material","sturdy","flimsy","cheap","quality"],
        "hi": ["बिल्ड","टिकाऊ","मटेरियल","क्वालिटी","मजबूत"],
        "kn": ["ಬಿಲ್ಡ್","ಟಿಕಾಊ","ಮೆಟೀರಿಯಲ್","ಗುಣಮಟ್ಟ"],
        "ta": ["கட்டிடம்","நீடித்த","பொருள்","தரம்"],
    },
    "comfort & fit": {
        "en": ["comfort","fit","wear","ear tip","cushion","tight","loose","blister","size"],
        "hi": ["आरामदायक","फिट","पहनना","कुशन","साइज"],
        "kn": ["ಆರಾಮ","ಫಿಟ್","ಗಾತ್ರ","ಧರಿಸು"],
        "ta": ["ஆறுதல்","பொருத்தம்","அளவு","அணிவு"],
    },
    "taste & flavor": {
        "en": ["taste","flavor","sweet","bitter","chocolate","vanilla","clump","mix","blend"],
        "hi": ["टेस्ट","फ्लेवर","मीठा","चॉकलेट","वनिला","मिक्स"],
        "kn": ["ರುಚಿ","ಫ್ಲೇವರ್","ಮಿಶ್ರಣ","ಚಾಕೊಲೇಟ್"],
        "ta": ["சுவை","ருசி","சாக்லேட்","கலவை"],
    },
    "price & value": {
        "en": ["price","value","worth","expensive","affordable","rupee","cost","money"],
        "hi": ["कीमत","वैल्यू","रुपये","महंगा","सस्ता"],
        "kn": ["ಬೆಲೆ","ಮೌಲ್ಯ","ರೂಪಾಯಿ","ದುಬಾರಿ"],
        "ta": ["விலை","மதிப்பு","ரூபாய்","விலையுயர்ந்த"],
    },
    "grip & traction": {
        "en": ["grip","traction","slip","sole","surface","road","wet"],
        "hi": ["ग्रिप","ट्रैक्शन","सोल","फिसलना"],
        "kn": ["ಗ್ರಿಪ್","ಟ್ರಾಕ್ಷನ್","ಸೋಲ್","ಜಾರು"],
        "ta": ["பிடி","ட்ராக்ஷன்","சோல்","வழுக்கல்"],
    },
    "connectivity": {
        "en": ["connect","bluetooth","pair","drop","disconnect","signal","range"],
        "hi": ["कनेक्टिविटी","ब्लूटूथ","पेयर","डिस्कनेक्ट"],
        "kn": ["ಕನೆಕ್ಟಿವಿಟಿ","ಬ್ಲೂಟೂತ್","ಡ್ರಾಪ್"],
        "ta": ["இணைப்பு","புளூடூத்","பிரிப்பு"],
    },
}

SARCASM_PATTERNS = [
    r"\boh great\b", r"\bbravo\b", r"sure.*?clum",
    r"amazing.*?stop", r"fantastic.*?broke",
    r"truly built to last", r"perfect.*?return",
    r"excellent.*?day [123]\b",
    r"(love|great|amazing|fantastic|excellent).{0,30}(terrible|broken|failed|stopped|awful|useless)",
]

def is_sarcastic(text: str) -> bool:
    t = text.lower()
    return any(re.search(p, t) for p in SARCASM_PATTERNS)

def get_sentiment(text: str) -> dict:
    """Returns {"label": "POSITIVE"/"NEGATIVE"/"NEUTRAL", "score": float}"""
    if not text or len(text.strip()) < 5:
        return {"label": "NEUTRAL", "score": 0.5}
    try:
        results = _SENTIMENT(text[:512])[0]
        # results is list of {"label":..., "score":...}
        scored = {r["label"].upper(): r["score"] for r in results}
        pos = scored.get("POSITIVE", 0)
        neg = scored.get("NEGATIVE", 0)
        if abs(pos - neg) < 0.15:
            return {"label": "NEUTRAL", "score": round(max(pos, neg), 3)}
        label = "POSITIVE" if pos > neg else "NEGATIVE"
        return {"label": label, "score": round(max(pos, neg), 3)}
    except Exception:
        return {"label": "NEUTRAL", "score": 0.5}

def _lang_key(lang: str) -> str:
    return {"Hindi":"hi","Kannada":"kn","Tamil":"ta"}.get(lang, "en")

def extract_feature_sentiments(text: str, lang: str = "English") -> dict:
    """Return {feature: {"label":..., "score":...}} for mentioned features."""
    lkey = _lang_key(lang)
    sentences = re.split(r"[.!?।]+", text)
    results = {}
    for feature, kw_map in FEATURES.items():
        keywords = kw_map.get("en", []) + kw_map.get(lkey, [])
        relevant = [s.strip() for s in sentences
                    if any(kw.lower() in s.lower() for kw in keywords) and s.strip()]
        if relevant:
            results[feature] = get_sentiment(". ".join(relevant))
    return results

# ────────────────────────────────────────────────────────────────────────────────
# MAIN ANALYSIS PIPELINE
# ────────────────────────────────────────────────────────────────────────────────

def analyse(df: pd.DataFrame) -> pd.DataFrame:
    """
    Input: DataFrame with at minimum 'review_text' column.
    Output: DataFrame with all analysis columns added.
    """
    df = df.copy()

    # Ensure required columns exist
    for col, default in [("review_id","R000"),("product_name","Unknown"),
                          ("product_category","Unknown"),("date","2024-01-01"),
                          ("language","")]:
        if col not in df.columns:
            df[col] = default

    df["date"] = pd.to_datetime(df["date"], errors="coerce").fillna(pd.Timestamp("2024-01-01"))

    # LAYER 1 — clean + detect language
    df["clean_text"]        = df["review_text"].apply(clean_text)
    df["detected_language"] = df.apply(
        lambda r: r["language"] if str(r.get("language","")).strip() not in ("","Unknown")
        else detect_language(r["clean_text"]),
        axis=1
    )

    # LAYER 1 — bot detection
    df["is_bot"] = df["clean_text"].apply(is_bot)

    # LAYER 1 — near-duplicate detection
    texts = df["clean_text"].tolist()
    dup_flags = [False] * len(texts)
    for i in range(len(texts)):
        if not dup_flags[i] and not df.iloc[i]["is_bot"]:
            for j in range(i+1, len(texts)):
                if not dup_flags[j] and not df.iloc[j]["is_bot"]:
                    if SequenceMatcher(None, texts[i].lower(), texts[j].lower()).ratio() >= 0.85:
                        dup_flags[j] = True
    df["is_duplicate"] = dup_flags

    # LAYER 2 — sarcasm
    df["is_sarcastic"] = df["clean_text"].apply(is_sarcastic)

    # analysis_flag: bot > duplicate > sarcastic > ok
    def flag(row):
        if row["is_bot"]:       return "bot"
        if row["is_duplicate"]: return "duplicate"
        if row["is_sarcastic"]: return "sarcastic"
        return "ok"
    df["analysis_flag"] = df.apply(flag, axis=1)

    # LAYER 2 — sentiment + features (skip bot/duplicate)
    overall_labels, overall_scores, feat_dicts, descriptions = [], [], [], []

    for _, row in df.iterrows():
        if row["analysis_flag"] in ("bot", "duplicate"):
            overall_labels.append("SKIPPED")
            overall_scores.append(0.0)
            feat_dicts.append({})
            descriptions.append("Excluded from analysis (bot or duplicate).")
            continue

        s = get_sentiment(row["clean_text"])
        overall_labels.append(s["label"])
        overall_scores.append(s["score"])

        feats = extract_feature_sentiments(row["clean_text"], row["detected_language"])
        feat_dicts.append(feats)

        # 2-3 line human-readable description
        feat_mentions = ", ".join(feats.keys()) if feats else "general product"
        conf_pct = int(s["score"] * 100)
        lang_note = f" (reviewed in {row['detected_language']})" if row["detected_language"] != "English" else ""
        desc = (
            f"This review is {s['label'].lower()} with {conf_pct}% confidence{lang_note}. "
            f"It mentions aspects related to: {feat_mentions}. "
        )
        if row["is_sarcastic"]:
            desc += "Note: This review contains sarcastic language and requires human verification."
        elif s["label"] == "NEGATIVE":
            neg_feats = [f for f, v in feats.items() if v["label"] == "NEGATIVE"]
            if neg_feats:
                desc += f"Main pain points: {', '.join(neg_feats)}."
        else:
            pos_feats = [f for f, v in feats.items() if v["label"] == "POSITIVE"]
            if pos_feats:
                desc += f"Praised aspects: {', '.join(pos_feats)}."
        descriptions.append(desc)

    df["overall_sentiment"]  = overall_labels
    df["overall_score"]      = overall_scores
    df["feature_sentiments"] = feat_dicts
    df["ai_description"]     = descriptions
    return df

# ────────────────────────────────────────────────────────────────────────────────
# LAYER 3 — TREND DETECTION
# ────────────────────────────────────────────────────────────────────────────────

def detect_trends(df: pd.DataFrame, window: int = 50) -> list[dict]:
    """
    Compare negative-mention rate for each feature between:
      - Recent N reviews  (sorted by date, last N)
      - Previous N reviews (the N before that)
    Returns list of trend alerts sorted by severity.
    """
    valid = df[df["analysis_flag"] == "ok"].copy()
    valid = valid.sort_values("date").reset_index(drop=True)

    n = min(window, len(valid) // 2)
    if n < 5:
        return []

    recent   = valid.tail(n)
    previous = valid.iloc[max(0, len(valid)-2*n) : len(valid)-n]

    alerts = []
    all_features = set()
    for fd in valid["feature_sentiments"]:
        all_features.update(fd.keys())

    for feature in all_features:
        def stats(subset):
            mentions = [row["feature_sentiments"][feature]
                        for _, row in subset.iterrows()
                        if feature in row["feature_sentiments"]]
            if not mentions:
                return 0.0, 0
            neg = sum(1 for m in mentions if m["label"] == "NEGATIVE")
            return round(100 * neg / len(mentions), 1), len(mentions)

        rec_pct, rec_n   = stats(recent)
        prev_pct, prev_n = stats(previous)
        if rec_n == 0:
            continue

        delta = round(rec_pct - prev_pct, 1)

        if   delta >= 20 and rec_pct >= 25: severity, ttype = "HIGH",     "EMERGING_COMPLAINT"
        elif delta >= 10 and rec_pct >= 15: severity, ttype = "MEDIUM",   "GROWING_CONCERN"
        elif delta <= -20 and prev_pct >= 20: severity, ttype = "POSITIVE","ISSUE_RESOLVED"
        else: continue

        # systemic vs isolated
        neg_reviews = [row for _, row in valid.iterrows()
                       if feature in row["feature_sentiments"]
                       and row["feature_sentiments"][feature]["label"] == "NEGATIVE"]
        scope = "SYSTEMIC" if len(neg_reviews) >= 3 else "ISOLATED"

        # human-readable summary
        direction = "increased" if delta > 0 else "decreased"
        summary = (
            f"Negative mentions for '{feature}' have {direction} from "
            f"{prev_pct}% to {rec_pct}% in the last {n} reviews (Δ {delta:+.1f}pp). "
            f"This is classified as {scope.lower()} — "
            f"{'affecting multiple reviewers across dates' if scope == 'SYSTEMIC' else 'limited to 1-2 reviewers'}. "
            f"Immediate action {'recommended' if severity == 'HIGH' else 'suggested'}."
        )

        alerts.append({
            "feature":       feature,
            "recent_pct":    rec_pct,
            "previous_pct":  prev_pct,
            "delta":         delta,
            "severity":      severity,
            "type":          ttype,
            "scope":         scope,
            "mention_count": rec_n,
            "summary":       summary,
        })

    alerts.sort(key=lambda x: {"HIGH":0,"MEDIUM":1,"POSITIVE":2}.get(x["severity"],3))
    return alerts

def get_insights(df: pd.DataFrame) -> dict:
    """Top-level executive summary for the report."""
    valid = df[df["analysis_flag"] == "ok"]
    total = len(df)
    pos   = len(valid[valid["overall_sentiment"] == "POSITIVE"])
    neg   = len(valid[valid["overall_sentiment"] == "NEGATIVE"])
    flagged = len(df[df["analysis_flag"].isin(["bot","duplicate"])])
    sarc  = len(df[df["analysis_flag"] == "sarcastic"])

    lang_counts = df["detected_language"].value_counts().to_dict()

    return {
        "total":          total,
        "valid":          len(valid),
        "positive":       pos,
        "negative":       neg,
        "positive_pct":   round(100*pos/max(len(valid),1), 1),
        "negative_pct":   round(100*neg/max(len(valid),1), 1),
        "flagged":        flagged,
        "sarcastic":      sarc,
        "languages":      lang_counts,
    }
