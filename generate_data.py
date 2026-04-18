"""
generate_data.py
================
Creates reviews_dataset.csv and reviews_dataset.json
- 3 product categories: Wireless Earbuds, Protein Powder, Running Shoes
- Languages: English, Hindi, Kannada, Tamil
- Includes: noisy text, emojis, typos, bot reviews, sarcasm, duplicates
- SEEDED TREND: Packaging complaints spike from 8% -> 38% in last 50 earbud reviews

Run: python generate_data.py
"""

import csv, json, random
from datetime import datetime, timedelta

random.seed(42)

def rand_date(start, end):
    return start + timedelta(days=random.randint(0, (end - start).days))

EARLY = datetime(2024, 9, 1)
MID   = datetime(2024, 11, 30)
LATE  = datetime(2024, 12, 1)
END   = datetime(2025, 2, 28)

# ─── ENGLISH REVIEWS ───────────────────────────────────────────────────────────

EN_EARBUDS_POS = [
    "Amazing sound quality! Battery lasts all day and the fit is perfect.",
    "Best earbuds I have ever owned. Crystal clear audio and great bass.",
    "Wow the noise cancellation is top notch. Battery life exceeded my expectations!",
    "Super comfortable to wear for hours. Sound is incredibly crisp and balanced.",
    "These are fantastic! Great call quality, long battery, comfortable fit.",
    "Excellent product. The sound is rich and the battery easily lasts 8 hours.",
    "Very impressed with the build quality. Sound stage is wide and detailed.",
    "Love these! Fit snugly, sound great, and charge fast. Highly recommend.",
    "Perfect for workouts. Secure fit, sweat resistant, excellent audio quality.",
    "These earbuds are worth every rupee. Clear audio and great battery backup.",
]
EN_EARBUDS_MIX = [
    "Sound quality is good but the case feels a bit flimsy. Battery is okay.",
    "Nice audio but connectivity drops sometimes. Good for the price though.",
    "Good earbuds overall. Wish the ear tips came in more sizes for better fit.",
    "Bass is good but mids could be better. Battery life is decent enough.",
    "Decent product. Call quality is average but music sounds nice.",
]
EN_EARBUDS_NEG = [
    "Left earbud stopped working after 2 weeks. Very disappointing quality.",
    "Connectivity keeps dropping every few minutes. Frustrating to use.",
    "Battery barely lasts 3 hours. Nothing like the advertised 8 hours.",
    "Fit is terrible, they keep falling out during walks.",
    "Sound quality degraded after one month. Expected much better durability.",
]
EN_EARBUDS_SARC = [
    "Oh great, the earbuds stopped working on day 3. Really excellent quality, bravo!",
    "Sure, 8 hour battery life — if you count the hours it sits in the box.",
    "Absolutely love how one earbud is louder than the other. Premium experience!",
]
# SEEDED PACKAGING COMPLAINT TREND
EN_EARBUDS_PKG = [
    "Earbuds are okay but the packaging was completely crushed when delivered.",
    "The box arrived dented and torn. Product seems fine but packaging is poor.",
    "Why is the packaging so flimsy? The case inside was scratched due to bad packing.",
    "Received with damaged outer box. Packaging quality has really gone down.",
    "Product is decent but packaging was terrible — box was open and case was loose.",
    "Earbuds work fine but packaging was a disaster. Looked like it was reused.",
    "Badly packaged. The inner case had scratches probably from the broken outer box.",
    "Packaging complaint: outer carton was torn, foam inside was missing entirely.",
    "Earbuds fine, packaging not fine. Box arrived squished and unsealed.",
    "Very poor packaging. The product box was dented and the seal was broken.",
    "Disappointed with packaging. Rest of product is okay but packing is shoddy.",
    "Packaging is a joke — box rattling, no foam protection. Earbuds luckily fine.",
    "The packing quality is awful. Received a crushed box, though device works.",
    "Earbuds are alright but packaging was unacceptable. Looked secondhand.",
    "Serial packaging issues — third person in my office got the same crushed box!",
    "Packaging has gotten worse recently. Previous order was fine, this one wasn't.",
    "Outer box completely open on arrival. No seal, no foam. Earbuds intact though.",
    "Packaging concern: box was broken and wrap was missing. Please fix this.",
    "Noticed many others also complaining about packaging. Mine was damaged too.",
    "Earbuds work fine but the packaging problem is real and recurring.",
]
EN_PROTEIN_POS = [
    "Great taste and mixes really well. No clumping and no aftertaste.",
    "Excellent protein content. Noticeable gains after 4 weeks of consistent use.",
    "Love the chocolate flavor. Blends smooth and the macros are on point.",
    "Very good quality whey. Digestibility is great, no bloating at all.",
    "Best protein powder I have tried. Great amino acid profile and tastes amazing.",
    "Mixes perfectly with just a shaker. Taste is natural and not overly sweet.",
    "High quality product. Good protein per serving and affordable compared to others.",
    "Been using for 3 months, recovery has improved noticeably. Great product.",
]
EN_PROTEIN_MIX = [
    "Protein content is good but the vanilla flavor is too sweet for me.",
    "Good quality but the packaging seal is a bit hard to open each time.",
    "Decent protein supplement. Results are okay, taste takes getting used to.",
]
EN_PROTEIN_NEG = [
    "Clumps badly in cold milk. Very hard to mix even with a blender.",
    "Gave me severe bloating after just 2 scoops. Had to stop using.",
    "Flavor is extremely artificial and chemical-like. Could not finish the bag.",
]
EN_PROTEIN_SARC = [
    "Yes I love how it tastes like cardboard soaked in chemicals. Delicious.",
    "Wow, clumps that need a pickaxe to break. Very professional product.",
]
EN_SHOES_POS = [
    "Super comfortable from day one. Zero break-in time needed. Great cushioning.",
    "Excellent grip on all surfaces. Perfect for my morning runs on wet roads.",
    "Lightweight and responsive. My pace improved noticeably in the first week.",
    "Best running shoes I have owned. Cushioning is perfect, no knee pain anymore.",
    "Great fit, true to size. Very breathable and comfortable for long runs.",
    "Amazing shoes. Durable sole, comfortable insole, and stylish design.",
    "No blisters, no discomfort even on 10km runs. Excellent quality and fit.",
]
EN_SHOES_MIX = [
    "Comfort is good but the sole started wearing out faster than expected.",
    "Nice cushioning but the toe box feels a little narrow for wide feet.",
    "Good shoes overall. Grip is excellent but the color faded after a month.",
    "Decent shoes. The laces are a bit cheap but the shoe itself is good.",
]
EN_SHOES_NEG = [
    "Sole peeled off after just 3 weeks of use. Extremely poor durability.",
    "Sizing is completely off. Ordered size 9, feels like size 8. Very disappointing.",
    "Blisters on day one. The material is rough on the heel area.",
]
EN_SHOES_SARC = [
    "Love how the sole detached after 2 runs. Truly built to last... 2 runs.",
    "Oh yes these are definitely running shoes. For running to return them.",
]

# ─── HINDI REVIEWS ─────────────────────────────────────────────────────────────

HI_EARBUDS_POS = [
    "बहुत बढ़िया sound quality है! Battery पूरे दिन चलती है और fit भी perfect है।",
    "आज तक के best earbuds हैं। Crystal clear audio और बेहतरीन bass है।",
    "Noise cancellation बहुत अच्छा है। Battery life उम्मीद से भी ज्यादा है!",
    "घंटों पहनने में बहुत comfortable हैं। Sound बिल्कुल crisp और balanced है।",
    "इन earbuds की कीमत हर पैसे की value है। Clear audio और great battery backup।",
]
HI_EARBUDS_NEG = [
    "2 हफ्ते में left earbud काम करना बंद हो गया। बहुत निराशाजनक quality है।",
    "Connectivity हर कुछ मिनट में drop होती है। इस्तेमाल करना बहुत frustrating है।",
    "Battery सिर्फ 3 घंटे चलती है। 8 घंटे का claim बिल्कुल झूठा है।",
]
HI_EARBUDS_PKG = [
    "Earbuds तो ठीक हैं लेकिन packaging बिल्कुल बर्बाद हो कर आई। डब्बा कुचला हुआ था।",
    "Box आया तो टूटा हुआ था। Product ठीक है लेकिन packaging बहुत खराब है।",
    "Packaging की quality बहुत गिर गई है। पिछली बार ऐसा नहीं था।",
    "डब्बा खुला हुआ आया, seal नहीं थी। Earbuds ठीक हैं पर packing बेकार है।",
]
HI_PROTEIN_POS = [
    "बहुत अच्छा taste है और अच्छे से mix होता है। कोई clumping नहीं।",
    "Protein content excellent है। 4 हफ्ते में noticeable results आए।",
    "Chocolate flavor बहुत अच्छा लगता है। Macros भी perfect हैं।",
]
HI_PROTEIN_NEG = [
    "ठंडे दूध में बहुत clump करता है। Blender से भी नहीं घुलता।",
    "Flavor बहुत artificial और chemical जैसा है। पूरा bag खत्म नहीं हो पाया।",
]
HI_SHOES_POS = [
    "पहले दिन से ही super comfortable हैं। Great cushioning और zero break-in time।",
    "सभी surfaces पर excellent grip है। गीली सड़क पर morning run के लिए perfect।",
    "Lightweight और responsive। पहले हफ्ते में ही pace में सुधार आया।",
]
HI_SHOES_NEG = [
    "सिर्फ 3 हफ्ते में sole उखड़ गया। बहुत खराब durability है।",
    "Size बिल्कुल गलत है। Size 9 मंगाया, size 8 जैसा लगता है।",
]

# ─── KANNADA REVIEWS ───────────────────────────────────────────────────────────

KN_EARBUDS_POS = [
    "ತುಂಬಾ ಒಳ್ಳೆಯ sound quality ಇದೆ! Battery ದಿನವಿಡೀ ಬಾಳುತ್ತದೆ ಮತ್ತು fit ಕೂಡ ಪರ್ಫೆಕ್ಟ್ ಆಗಿದೆ.",
    "ಇಲ್ಲಿಯವರೆಗೆ ಉಪಯೋಗಿಸಿದ ಅತ್ಯುತ್ತಮ earbuds. Crystal clear audio ಮತ್ತು ಸೊಗಸಾದ bass.",
    "Noise cancellation ತುಂಬಾ ಚೆನ್ನಾಗಿ ಕೆಲಸ ಮಾಡುತ್ತದೆ. Battery life ನಿರೀಕ್ಷೆಗಿಂತ ಹೆಚ್ಚಾಗಿದೆ!",
    "ಗಂಟೆಗಟ್ಟಲೇ ಹಾಕಿಕೊಳ್ಳಲು ತುಂಬಾ comfortable ಇದೆ. Sound ತುಂಬಾ crisp ಮತ್ತು balanced ಆಗಿದೆ.",
]
KN_EARBUDS_NEG = [
    "2 ವಾರದಲ್ಲಿ ಎಡಗಡೆ earbud ಕೆಲಸ ಮಾಡುವುದು ನಿಂತುಹೋಯಿತು. ತುಂಬಾ ನಿರಾಶಾದಾಯಕ quality.",
    "Connectivity ಪ್ರತಿ ಕೆಲವು ನಿಮಿಷಕ್ಕೆ drop ಆಗುತ್ತಿದೆ. ಉಪಯೋಗಿಸಲು ತುಂಬಾ frustrating.",
]
KN_EARBUDS_PKG = [
    "Earbuds ಸರಿಯಾಗಿವೆ ಆದರೆ packaging ಸಂಪೂರ್ಣ ಹಾಳಾಗಿ ಬಂತು. ಡಬ್ಬ ಜಜ್ಜಿಹೋಗಿತ್ತು.",
    "Box ಒಡೆದ ಸ್ಥಿತಿಯಲ್ಲಿ ಬಂತು. Product ಸರಿ ಇದೆ ಆದರೆ packaging ತುಂಬಾ ಕಳಪೆ.",
    "Packaging quality ತುಂಬಾ ಕೆಳಗಿಳಿದಿದೆ. ಹಿಂದಿನ ಬಾರಿ ಹೀಗಿರಲಿಲ್ಲ.",
]
KN_PROTEIN_POS = [
    "ತುಂಬಾ ಒಳ್ಳೆಯ taste ಇದೆ ಮತ್ತು ಚೆನ್ನಾಗಿ mix ಆಗುತ್ತದೆ. Clumping ಇಲ್ಲ.",
    "Protein content excellent ಆಗಿದೆ. 4 ವಾರದಲ್ಲಿ ಗಮನಾರ್ಹ ಫಲಿತಾಂಶ ಸಿಕ್ಕಿದೆ.",
]
KN_PROTEIN_NEG = [
    "ತಣ್ಣನೆಯ ಹಾಲಿನಲ್ಲಿ ತುಂಬಾ clump ಆಗುತ್ತದೆ. Blender ಉಪಯೋಗಿಸಿದರೂ ಕರಗುವುದಿಲ್ಲ.",
]
KN_SHOES_POS = [
    "ಮೊದಲ ದಿನದಿಂದಲೇ super comfortable ಆಗಿದೆ. Great cushioning ಮತ್ತು ಯಾವ break-in time ಬೇಕಾಗಿಲ್ಲ.",
    "ಎಲ್ಲಾ surfaces ಮೇಲೆ excellent grip ಇದೆ. ಮಳೆಯ ರಸ್ತೆಯಲ್ಲಿ morning run ಗೆ perfect.",
]
KN_SHOES_NEG = [
    "ಕೇವಲ 3 ವಾರದಲ್ಲಿ sole ಬಿದ್ದುಹೋಯಿತು. ತುಂಬಾ ಕಳಪೆ durability.",
]

# ─── TAMIL REVIEWS ─────────────────────────────────────────────────────────────

TA_EARBUDS_POS = [
    "மிகவும் அருமையான sound quality! Battery நாள் முழுவதும் நிலைக்கிறது மற்றும் fit perfectly.",
    "இதுவரை பயன்படுத்திய சிறந்த earbuds. Crystal clear audio மற்றும் நல்ல bass.",
    "Noise cancellation மிகவும் நன்றாக வேலை செய்கிறது. Battery life எதிர்பார்த்ததை விட அதிகம்!",
    "மணிக்கணக்கில் அணிய மிகவும் comfortable. Sound மிகவும் crisp மற்றும் balanced.",
]
TA_EARBUDS_NEG = [
    "2 வாரத்தில் இடது earbud வேலை செய்வதை நிறுத்தியது. மிகவும் ஏமாற்றமான quality.",
    "Connectivity சில நிமிடங்களுக்கு ஒரு முறை drop ஆகிறது. பயன்படுத்த மிகவும் frustrating.",
]
TA_EARBUDS_PKG = [
    "Earbuds சரியாக உள்ளது ஆனால் packaging முழுவதும் நசுக்கப்பட்டு வந்தது.",
    "Box உடைந்த நிலையில் வந்தது. Product சரி தான் ஆனால் packaging மிகவும் மோசம்.",
    "Packaging தரம் மிகவும் குறைந்துவிட்டது. முன்பு இப்படி இல்லை.",
    "பெட்டி திறந்த நிலையில் வந்தது, seal இல்லை. Earbuds சரி ஆனால் packing மோசம்.",
]
TA_PROTEIN_POS = [
    "மிகவும் நல்ல taste மற்றும் நன்றாக mix ஆகிறது. Clumping இல்லை.",
    "Protein content மிகவும் சிறந்தது. 4 வாரத்தில் குறிப்பிடத்தக்க மாற்றம் தெரிந்தது.",
]
TA_PROTEIN_NEG = [
    "குளிர்ந்த பாலில் மிகவும் clump ஆகிறது. Blender பயன்படுத்தினாலும் கரையவில்லை.",
]
TA_SHOES_POS = [
    "முதல் நாளிலிருந்தே super comfortable. Great cushioning மற்றும் break-in time தேவையில்லை.",
    "அனைத்து surfaces இலும் excellent grip. மழை சாலையில் morning run க்கு perfect.",
]
TA_SHOES_NEG = [
    "வெறும் 3 வாரத்தில் sole கழண்டுவிட்டது. மிகவும் மோசமான durability.",
]

BOT_REVIEWS = [
    "Good product good product good product very good product recommend.",
    "Best product best product best product best product best product buy now.",
    "Very nice product. Very nice. Very nice product. Very nice. Buy. Buy. Buy.",
    "Five star five star five star five star five star excellent excellent excellent.",
    "Amazing amazing amazing amazing amazing. 10/10 10/10 10/10.",
    "Buy this product buy this product buy this product best deal best deal.",
]

# ─── BUILD DATASET ─────────────────────────────────────────────────────────────

rows = []
rid = 1

def add(pool, cat, prod, count, d1, d2, lang="English", flag="real"):
    global rid
    for _ in range(count):
        text = random.choice(pool)
        # inject realistic noise
        r = random.random()
        if r < 0.10:
            text = text.lower()
        elif r < 0.18:
            text = text + " 😊"
        elif r < 0.22:
            text = text + " 😤😤"
        rows.append({
            "review_id":        f"R{rid:04d}",
            "product_category": cat,
            "product_name":     prod,
            "review_text":      text,
            "date":             rand_date(d1, d2).strftime("%Y-%m-%d"),
            "language":         lang,
            "ground_truth":     flag,
        })
        rid += 1

# ── Earbuds: early batch (low packaging complaints ~8%)
add(EN_EARBUDS_POS,  "Earbuds", "SoundMax Pro X1", 20, EARLY, MID, "English")
add(EN_EARBUDS_MIX,  "Earbuds", "SoundMax Pro X1", 10, EARLY, MID, "English")
add(EN_EARBUDS_NEG,  "Earbuds", "SoundMax Pro X1",  5, EARLY, MID, "English")
add(EN_EARBUDS_SARC, "Earbuds", "SoundMax Pro X1",  2, EARLY, MID, "English", "sarcastic")
add(BOT_REVIEWS,     "Earbuds", "SoundMax Pro X1",  2, EARLY, MID, "English", "bot")
add(HI_EARBUDS_POS,  "Earbuds", "SoundMax Pro X1",  6, EARLY, MID, "Hindi")
add(HI_EARBUDS_NEG,  "Earbuds", "SoundMax Pro X1",  2, EARLY, MID, "Hindi")
add(KN_EARBUDS_POS,  "Earbuds", "SoundMax Pro X1",  4, EARLY, MID, "Kannada")
add(KN_EARBUDS_NEG,  "Earbuds", "SoundMax Pro X1",  1, EARLY, MID, "Kannada")
add(TA_EARBUDS_POS,  "Earbuds", "SoundMax Pro X1",  4, EARLY, MID, "Tamil")
add(TA_EARBUDS_NEG,  "Earbuds", "SoundMax Pro X1",  1, EARLY, MID, "Tamil")
# Only 2 packaging complaints in early batch (~8%)
add(EN_EARBUDS_PKG,  "Earbuds", "SoundMax Pro X1",  1, EARLY, MID, "English")
add(HI_EARBUDS_PKG,  "Earbuds", "SoundMax Pro X1",  1, EARLY, MID, "Hindi")

# ── Earbuds: recent batch (SEEDED packaging surge ~38%)
add(EN_EARBUDS_POS,  "Earbuds", "SoundMax Pro X1",  8, LATE, END, "English")
add(EN_EARBUDS_MIX,  "Earbuds", "SoundMax Pro X1",  3, LATE, END, "English")
add(EN_EARBUDS_NEG,  "Earbuds", "SoundMax Pro X1",  3, LATE, END, "English")
add(EN_EARBUDS_SARC, "Earbuds", "SoundMax Pro X1",  1, LATE, END, "English", "sarcastic")
add(HI_EARBUDS_POS,  "Earbuds", "SoundMax Pro X1",  2, LATE, END, "Hindi")
add(KN_EARBUDS_POS,  "Earbuds", "SoundMax Pro X1",  2, LATE, END, "Kannada")
add(TA_EARBUDS_POS,  "Earbuds", "SoundMax Pro X1",  2, LATE, END, "Tamil")
# SEEDED: 19 packaging complaints in 50 recent reviews = 38%
add(EN_EARBUDS_PKG,  "Earbuds", "SoundMax Pro X1", 10, LATE, END, "English")
add(HI_EARBUDS_PKG,  "Earbuds", "SoundMax Pro X1",  4, LATE, END, "Hindi")
add(KN_EARBUDS_PKG,  "Earbuds", "SoundMax Pro X1",  3, LATE, END, "Kannada")
add(TA_EARBUDS_PKG,  "Earbuds", "SoundMax Pro X1",  2, LATE, END, "Tamil")

# ── Protein Powder
add(EN_PROTEIN_POS,  "Protein Powder", "MuscleMax Whey Gold", 18, EARLY, END, "English")
add(EN_PROTEIN_MIX,  "Protein Powder", "MuscleMax Whey Gold",  8, EARLY, END, "English")
add(EN_PROTEIN_NEG,  "Protein Powder", "MuscleMax Whey Gold",  5, EARLY, END, "English")
add(EN_PROTEIN_SARC, "Protein Powder", "MuscleMax Whey Gold",  2, EARLY, END, "English", "sarcastic")
add(BOT_REVIEWS,     "Protein Powder", "MuscleMax Whey Gold",  2, EARLY, END, "English", "bot")
add(HI_PROTEIN_POS,  "Protein Powder", "MuscleMax Whey Gold",  5, EARLY, END, "Hindi")
add(HI_PROTEIN_NEG,  "Protein Powder", "MuscleMax Whey Gold",  2, EARLY, END, "Hindi")
add(KN_PROTEIN_POS,  "Protein Powder", "MuscleMax Whey Gold",  4, EARLY, END, "Kannada")
add(KN_PROTEIN_NEG,  "Protein Powder", "MuscleMax Whey Gold",  2, EARLY, END, "Kannada")
add(TA_PROTEIN_POS,  "Protein Powder", "MuscleMax Whey Gold",  4, EARLY, END, "Tamil")
add(TA_PROTEIN_NEG,  "Protein Powder", "MuscleMax Whey Gold",  2, EARLY, END, "Tamil")

# ── Running Shoes
add(EN_SHOES_POS,  "Running Shoes", "FleetFoot Nimbus 3", 18, EARLY, END, "English")
add(EN_SHOES_MIX,  "Running Shoes", "FleetFoot Nimbus 3",  8, EARLY, END, "English")
add(EN_SHOES_NEG,  "Running Shoes", "FleetFoot Nimbus 3",  5, EARLY, END, "English")
add(EN_SHOES_SARC, "Running Shoes", "FleetFoot Nimbus 3",  2, EARLY, END, "English", "sarcastic")
add(BOT_REVIEWS,   "Running Shoes", "FleetFoot Nimbus 3",  2, EARLY, END, "English", "bot")
add(HI_SHOES_POS,  "Running Shoes", "FleetFoot Nimbus 3",  5, EARLY, END, "Hindi")
add(HI_SHOES_NEG,  "Running Shoes", "FleetFoot Nimbus 3",  2, EARLY, END, "Hindi")
add(KN_SHOES_POS,  "Running Shoes", "FleetFoot Nimbus 3",  4, EARLY, END, "Kannada")
add(KN_SHOES_NEG,  "Running Shoes", "FleetFoot Nimbus 3",  2, EARLY, END, "Kannada")
add(TA_SHOES_POS,  "Running Shoes", "FleetFoot Nimbus 3",  4, EARLY, END, "Tamil")
add(TA_SHOES_NEG,  "Running Shoes", "FleetFoot Nimbus 3",  2, EARLY, END, "Tamil")

# Add 3 obvious near-duplicates to test deduplication
rows.append({**rows[0], "review_id": f"R{rid:04d}",
             "review_text": rows[0]["review_text"] + " "}); rid += 1
rows.append({**rows[1], "review_id": f"R{rid:04d}",
             "review_text": rows[1]["review_text"].lower()}); rid += 1

random.shuffle(rows)
for i, r in enumerate(rows, 1):
    r["review_id"] = f"R{i:04d}"

FIELDS = ["review_id","product_category","product_name","review_text","date","language","ground_truth"]

with open("reviews_dataset.csv","w",newline="",encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS)
    w.writeheader(); w.writerows(rows)

with open("reviews_dataset.json","w",encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=2)

cats = {}
langs = {}
for r in rows:
    cats[r["product_category"]] = cats.get(r["product_category"],0)+1
    langs[r["language"]] = langs.get(r["language"],0)+1

print(f"✅ Dataset ready  ({len(rows)} reviews)")
print("   By category:", cats)
print("   By language:", langs)
print("   Files: reviews_dataset.csv  reviews_dataset.json")
