# 🔍 Customer Review Intelligence Platform
### Hack Malenadu '26 — Consumer & Retail Track

---

## What this does

| Layer | What's built |
|---|---|
| **Layer 1 — Ingestion** | CSV upload, JSON upload, paste text · Bot detection · Near-duplicate clustering · Language detection (EN/HI/KN/TA) |
| **Layer 2 — Sentiment** | Overall + 10 feature-level scores · Confidence % · Sarcasm flagging · 2-3 line AI description per review |
| **Layer 3 — Trends** | Batch comparison (recent 50 vs prev 50) · % delta · SYSTEMIC vs ISOLATED · Actionable alert text |

---

## Setup (Run once)

```bash
# 1. Go into the project folder
cd hackathon

# 2. Create a virtual environment
python -m venv venv

# 3. Activate it
#    Windows:
venv\Scripts\activate
#    Mac / Linux:
source venv/bin/activate

# 4. Install packages  (~3-5 min first time)
pip install -r requirements.txt

# 5. Generate the sample dataset
python generate_data.py

# 6. Launch the dashboard
streamlit run app.py
```

Browser opens at **http://localhost:8501**

---

## Files

```
hackathon/
├── app.py               ← Streamlit dashboard  (run this)
├── analyzer.py          ← All AI/NLP logic
├── generate_data.py     ← Makes the sample dataset
├── requirements.txt     ← pip packages
└── README.md            ← This file
```

---

## Dataset details

| Product | Reviews | Languages |
|---|---|---|
| SoundMax Pro X1 (Earbuds) | ~90 | EN + HI + KN + TA |
| MuscleMax Whey Gold (Protein) | ~54 | EN + HI + KN + TA |
| FleetFoot Nimbus 3 (Shoes) | ~54 | EN + HI + KN + TA |

**Seeded trend:** Packaging complaints for earbuds rise from **8% → 38%** in last 50 reviews.
Judges can verify this via the "🚨 Trend Alerts" section — it appears as a **HIGH / SYSTEMIC** alert.

---

## What judges will see

- **Language badges** on every review (detected automatically)
- **3 clean graphs** — Sentiment donut, Feature bar chart, Time-series line
- **Trend alerts** with plain English explanation: *"Negative mentions for 'packaging' have increased from 8.0% to 38.0% in the last 50 reviews (Δ +30.0pp). This is classified as systemic…"*
- **Per-review AI description**: 2-3 lines summarising sentiment, features mentioned, and pain points
- **Downloadable CSV + TXT report**
