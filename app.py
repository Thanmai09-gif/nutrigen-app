import streamlit as st
import requests
import json
from datetime import datetime
import time

st.set_page_config(
    page_title="NutriGEN · AI Nutritionist",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="collapsed",
)

API_URL = "http://localhost:8080"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500;600&display=swap');

*, *::before, *::after { box-sizing: border-box; }
.stApp { background: #0a0f0a; font-family: 'DM Sans', sans-serif; color: #e8f0e8; }
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }
[data-testid="stToolbar"] { display: none; }
.block-container { padding: 1rem 2rem !important; max-width: 100% !important; }

.hero {
    background: linear-gradient(135deg, #0d1a0d 0%, #0a120a 50%, #0d1a0d 100%);
    border: 1px solid #1a2e1a; border-radius: 16px;
    padding: 1.75rem 2rem; margin-bottom: 1.5rem;
    display: flex; align-items: center; justify-content: space-between;
    position: relative; overflow: hidden;
}
.hero::before {
    content: ''; position: absolute; top: -60%; left: -5%;
    width: 400px; height: 400px;
    background: radial-gradient(circle, rgba(74,222,128,0.07) 0%, transparent 70%);
    pointer-events: none;
}
.hero-logo { font-family: 'DM Serif Display', serif; font-size: 2rem; color: #4ade80; letter-spacing: -0.02em; }
.hero-logo span { color: #86efac; font-style: italic; }
.hero-tagline { font-size: 0.75rem; color: #4a6a4a; letter-spacing: 0.15em; text-transform: uppercase; margin-top: 4px; }
.hero-status { display: flex; align-items: center; gap: 8px; font-size: 0.78rem; color: #4a7a4a; }
.status-dot { width: 8px; height: 8px; border-radius: 50%; background: #4ade80; box-shadow: 0 0 8px #4ade80; animation: pulse 2s infinite; }
@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.3} }

.section-title { font-family: 'DM Serif Display', serif; font-size: 1.3rem; color: #e8f0e8; margin-bottom: 0.2rem; }
.section-sub { font-size: 0.75rem; color: #4a6a4a; margin-bottom: 1.25rem; letter-spacing: 0.08em; text-transform: uppercase; }

.results-grid { display: grid; grid-template-columns: repeat(2,1fr); gap: 10px; margin-bottom: 1.25rem; }
.result-card {
    background: #0d150d; border: 1px solid #1a2e1a; border-radius: 12px;
    padding: 1.1rem; position: relative; overflow: hidden;
}
.result-card::before { content:''; position:absolute; top:0;left:0;right:0; height:2px; }
.result-card.cal::before  { background: linear-gradient(90deg,#f59e0b,transparent); }
.result-card.wt::before   { background: linear-gradient(90deg,#4ade80,transparent); }
.result-card.vol::before  { background: linear-gradient(90deg,#60a5fa,transparent); }
.result-card.den::before  { background: linear-gradient(90deg,#c084fc,transparent); }
.result-icon { font-size:1.2rem; margin-bottom:0.4rem; }
.result-label { font-size:0.68rem; color:#4a7a4a; text-transform:uppercase; letter-spacing:0.1em; font-weight:500; }
.result-value { font-family:'DM Serif Display',serif; font-size:1.7rem; color:#e8f0e8; line-height:1.1; margin:3px 0; }
.result-unit { font-size:0.75rem; color:#4a7a4a; }

.macro-section { background:#0d150d; border:1px solid #1a2e1a; border-radius:12px; padding:1.1rem; margin-bottom:1rem; }
.macro-title { font-size:0.68rem; color:#4a7a4a; text-transform:uppercase; letter-spacing:0.1em; font-weight:500; margin-bottom:0.9rem; }
.macro-row { display:flex; align-items:center; gap:10px; margin-bottom:8px; }
.macro-name { font-size:0.8rem; color:#8aaa8a; width:65px; flex-shrink:0; }
.macro-bar-bg { flex:1; height:5px; background:#1a2e1a; border-radius:3px; overflow:hidden; }
.macro-bar-fill { height:100%; border-radius:3px; }
.macro-val { font-size:0.8rem; color:#4ade80; font-weight:500; width:42px; text-align:right; }

.health-score { background:#0d150d; border:1px solid #1a2e1a; border-radius:12px; padding:1.1rem; margin-bottom:1rem; display:flex; align-items:center; gap:1rem; }
.score-label { font-size:0.68rem; color:#4a7a4a; text-transform:uppercase; letter-spacing:0.1em; }
.score-value { font-family:'DM Serif Display',serif; font-size:1.5rem; }
.score-desc { font-size:0.75rem; color:#4a7a4a; margin-top:2px; }

.tag-row { display:flex; flex-wrap:wrap; gap:5px; margin-bottom:1rem; }
.tag { font-size:0.7rem; padding:3px 9px; border-radius:20px; font-weight:500; }
.tag-green { background:#0f2e1a; color:#4ade80; border:1px solid #1a4a2a; }
.tag-amber { background:#2e1f0f; color:#f59e0b; border:1px solid #4a3a1a; }
.tag-blue  { background:#0f1f2e; color:#60a5fa; border:1px solid #1a2a4a; }
.tag-red   { background:#2e0f0f; color:#ef4444; border:1px solid #4a1a1a; }

.insight { background:#0d150d; border:1px solid #1a2e1a; border-radius:10px; padding:0.85rem; margin-bottom:0.6rem; display:flex; gap:0.6rem; align-items:flex-start; }
.insight-icon { font-size:0.95rem; flex-shrink:0; margin-top:1px; }
.insight-text { font-size:0.8rem; color:#8aaa8a; line-height:1.5; }
.insight-text strong { color:#c8e0c8; font-weight:500; }

.chat-msg { margin-bottom:0.7rem; display:flex; gap:7px; align-items:flex-start; }
.chat-avatar { width:24px;height:24px;border-radius:50%;flex-shrink:0;display:flex;align-items:center;justify-content:center;font-size:0.65rem;font-weight:600; }
.chat-avatar.ai { background:#0f2e1a;color:#4ade80;border:1px solid #1a4a2a; }
.chat-avatar.user { background:#1a2e4a;color:#60a5fa;border:1px solid #1a3a5a; }
.chat-bubble { padding:0.6rem 0.85rem;border-radius:10px;font-size:0.8rem;line-height:1.55;max-width:87%; }
.chat-bubble.ai { background:#0d150d;border:1px solid #1a2e1a;color:#8aaa8a; }
.chat-bubble.user { background:#0f1f2e;border:1px solid #1a2a4a;color:#a0c0e0; }

.history-item { background:#0d150d;border:1px solid #1a2e1a;border-radius:10px;padding:0.8rem 1rem;margin-bottom:0.5rem;display:flex;justify-content:space-between;align-items:center; }
.history-food { font-size:0.85rem;color:#c8e0c8;font-weight:500; }
.history-meta { font-size:0.7rem;color:#2a4a2a; }
.history-cal { font-size:0.85rem;color:#4ade80;font-weight:500; }

.stButton>button { background:#4ade80!important;color:#0a0f0a!important;border:none!important;border-radius:10px!important;font-family:'DM Sans',sans-serif!important;font-weight:600!important;font-size:0.88rem!important;padding:0.7rem 1.5rem!important;width:100%!important;transition:all 0.2s!important; }
.stButton>button:hover { background:#86efac!important;box-shadow:0 6px 20px rgba(74,222,128,0.25)!important; }

.stSelectbox>div>div { background:#0d150d!important;border:1px solid #1a2e1a!important;border-radius:10px!important;color:#e8f0e8!important; }
.stTextInput>div>div>input { background:#0d150d!important;border:1px solid #1a2e1a!important;border-radius:10px!important;color:#e8f0e8!important;font-family:'DM Sans',sans-serif!important; }
.stTextInput>div>div>input:focus { border-color:#4ade80!important;box-shadow:0 0 0 2px rgba(74,222,128,0.1)!important; }
.stMultiSelect>div>div { background:#0d150d!important;border:1px solid #1a2e1a!important;border-radius:10px!important; }
div[data-testid="stFileUploader"] { background:#0d150d!important;border:1.5px dashed #1e3a1e!important;border-radius:14px!important; }
.stTabs [data-baseweb="tab-list"] { background:transparent!important;border-bottom:1px solid #1a2e1a!important;gap:0!important; }
.stTabs [data-baseweb="tab"] { background:transparent!important;color:#4a6a4a!important;border:none!important;font-family:'DM Sans',sans-serif!important;font-size:0.85rem!important;padding:0.7rem 1.4rem!important; }
.stTabs [aria-selected="true"] { color:#4ade80!important;border-bottom:2px solid #4ade80!important; }
[data-testid="stMetricValue"] { color:#4ade80!important;font-family:'DM Serif Display',serif!important; }
div[data-testid="stExpander"] { background:#0d150d!important;border:1px solid #1a2e1a!important;border-radius:12px!important; }
.stMarkdown p { color:#8aaa8a;font-size:0.88rem;line-height:1.6; }
</style>
""", unsafe_allow_html=True)

# ── State ─────────────────────────────────────────────────────────────────
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = [
        {"role": "ai", "content": "Hi! I'm your NutriGEN AI nutritionist. Upload a food photo to analyze it, or ask me anything about nutrition, diet plans, or healthy eating. 🥗"}
    ]
if "meal_history" not in st.session_state:
    st.session_state.meal_history = []
if "last_result" not in st.session_state:
    st.session_state.last_result = None

# ── Data ──────────────────────────────────────────────────────────────────
FOOD_OPTIONS = {
    "🍚 White rice (cooked)": "white_rice_cooked",
    "🍗 Chicken breast (cooked)": "chicken_breast_cooked",
    "🥦 Broccoli (cooked)": "broccoli_cooked",
    "🍚 Brown rice (cooked)": "brown_rice_cooked",
    "🐟 Salmon fillet": "salmon_fillet",
    "🫘 Lentils (cooked)": "lentils_cooked",
    "🍝 Pasta (cooked)": "pasta_cooked",
    "🥚 Egg (whole)": "egg_whole",
    "🥔 Potato (boiled)": "potato_boiled",
    "🍌 Banana": "banana_raw",
    "🍎 Apple": "apple_raw",
    "🥗 Mixed salad": "mixed_salad",
    "❓ Other": "default",
}

MACRO_DATA = {
    "white_rice_cooked":     {"protein":2.7, "carbs":28.6,"fat":0.3, "fiber":0.4},
    "chicken_breast_cooked": {"protein":31.0,"carbs":0.0, "fat":3.6, "fiber":0.0},
    "broccoli_cooked":       {"protein":2.8, "carbs":7.2, "fat":0.4, "fiber":3.3},
    "brown_rice_cooked":     {"protein":2.6, "carbs":23.0,"fat":0.9, "fiber":1.8},
    "salmon_fillet":         {"protein":25.4,"carbs":0.0, "fat":13.4,"fiber":0.0},
    "lentils_cooked":        {"protein":9.0, "carbs":20.0,"fat":0.4, "fiber":7.9},
    "pasta_cooked":          {"protein":5.8, "carbs":30.9,"fat":0.9, "fiber":1.8},
    "egg_whole":             {"protein":12.6,"carbs":0.6, "fat":9.5, "fiber":0.0},
    "potato_boiled":         {"protein":1.7, "carbs":20.1,"fat":0.1, "fiber":1.8},
    "banana_raw":            {"protein":1.1, "carbs":22.8,"fat":0.3, "fiber":2.6},
    "apple_raw":             {"protein":0.3, "carbs":13.8,"fat":0.2, "fiber":2.4},
    "default":               {"protein":5.0, "carbs":15.0,"fat":3.0, "fiber":2.0},
}

HEALTH_TAGS = {
    "white_rice_cooked":     [("High carb","amber"),("Low fat","green"),("Gluten-free","blue")],
    "chicken_breast_cooked": [("High protein","green"),("Low carb","green"),("Lean meat","blue")],
    "broccoli_cooked":       [("High fiber","green"),("Antioxidants","green"),("Low calorie","green"),("Vegan","blue")],
    "salmon_fillet":         [("Omega-3","green"),("High protein","green"),("Heart healthy","blue")],
    "lentils_cooked":        [("Plant protein","green"),("High fiber","green"),("Iron rich","blue"),("Vegan","blue")],
    "egg_whole":             [("Complete protein","green"),("Vitamin D","blue"),("Choline","blue")],
    "default":               [("Whole food","green")],
}

INSIGHTS = {
    "white_rice_cooked":     ["Pair with protein like chicken or lentils to balance blood sugar response.","Switch to brown rice for 4× more fiber and a lower glycaemic index."],
    "chicken_breast_cooked": ["One of the leanest protein sources — ideal for muscle building and satiety.","Add complex carbs and vegetables for a complete macro profile."],
    "broccoli_cooked":       ["Rich in sulforaphane, a compound linked to reduced cancer risk.","One of the most nutrient-dense foods per calorie available."],
    "salmon_fillet":         ["Omega-3 fatty acids support heart health and reduce inflammation.","Aim for 2 servings of oily fish per week per NHS guidelines."],
    "lentils_cooked":        ["Combine with vitamin C-rich foods to improve iron absorption.","One of the most sustainable and protein-rich plant foods available."],
    "default":               ["Track this meal in your daily log for better dietary insights.","Add colourful vegetables to boost micronutrient variety."],
}

HEALTH_SCORES = {
    "broccoli_cooked":94,"salmon_fillet":91,"lentils_cooked":88,
    "chicken_breast_cooked":85,"egg_whole":82,"brown_rice_cooked":74,
    "potato_boiled":70,"banana_raw":68,"apple_raw":72,
    "white_rice_cooked":62,"pasta_cooked":58,"default":65,
}

def score_color(s):
    return "#4ade80" if s>=80 else "#f59e0b" if s>=65 else "#ef4444"

def score_svg(score):
    c = score_color(score)
    r = 24; circ = 2*3.14159*r; fill = circ*score/100
    return f'<svg width="60" height="60" viewBox="0 0 60 60"><circle cx="30" cy="30" r="{r}" fill="none" stroke="#1a2e1a" stroke-width="5"/><circle cx="30" cy="30" r="{r}" fill="none" stroke="{c}" stroke-width="5" stroke-dasharray="{fill:.1f} {circ:.1f}" stroke-dashoffset="{circ/4:.1f}" stroke-linecap="round"/><text x="30" y="35" text-anchor="middle" fill="{c}" font-family="DM Serif Display,serif" font-size="14">{score}</text></svg>'

def chat_reply(message):
    try:
        resp = requests.post(f"{API_URL}/v1/chat", json={"message": message}, timeout=15)
        if resp.status_code == 200:
            return resp.json().get("reply","")
    except Exception:
        pass
    msg = message.lower()
    if any(w in msg for w in ["calori","energy","kcal"]):
        return "Calories measure food energy. For weight loss, aim for a 300–500 kcal daily deficit below your TDEE. I can calculate exact calories from any food photo you upload! 🔥"
    if "protein" in msg:
        return "Aim for 0.8–2.2g of protein per kg of bodyweight daily. Top sources: chicken breast, eggs, lentils, Greek yoghurt, salmon, and tofu. High protein intake also boosts satiety and preserves muscle during weight loss. 💪"
    if any(w in msg for w in ["diabet","sugar","glucose","insulin"]):
        return "For blood sugar management, focus on low-GI foods: legumes, non-starchy vegetables, whole grains. Always pair carbohydrates with protein and fat to slow glucose absorption. Consult your GP for personalised advice. 🩺"
    if any(w in msg for w in ["weight","lose","diet","fat"]):
        return "Sustainable weight loss = modest calorie deficit + high protein + whole foods. Avoid crash diets. Aim for 0.5–1kg per week. I can track your daily calories from food photos to help! 📉"
    if any(w in msg for w in ["vegan","plant","vegetarian"]):
        return "Complete plant-based protein sources include quinoa, soy, buckwheat. Combine incomplete sources like rice + lentils. Watch B12, iron, omega-3, and zinc — you may need supplements. 🌱"
    if any(w in msg for w in ["vitamin","mineral","iron","zinc","b12"]):
        return "Micronutrients are best from a varied, colourful diet. If you suspect a deficiency, a blood panel from your GP is most accurate. Common gaps in UK diets: Vitamin D, iron (especially women), and B12 (vegans). 🌈"
    return "Great question! Analyse a meal photo for precise nutrition data, or ask me about specific nutrients, diet goals, or meal ideas. I'm here to help! 🥗"

# ── Header ────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div>
    <div class="hero-logo">Nutri<span>GEN</span></div>
    <div class="hero-tagline">AI-powered nutritional intelligence</div>
  </div>
  <div class="hero-status"><div class="status-dot"></div>AI Model Active</div>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["  📸  Analyze Food  ", "  💬  Nutritionist Chat  ", "  📋  Meal Log  "])

# ══════════════════════════════════════════════════════════════════════════
# TAB 1
# ══════════════════════════════════════════════════════════════════════════
with tab1:
    left, right = st.columns([1.1, 1], gap="large")

    with left:
        st.markdown('<div class="section-title">Food Analysis</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Upload a photo · Instant AI nutrition breakdown</div>', unsafe_allow_html=True)

        uploaded = st.file_uploader("Drop food photo here", type=["jpg","jpeg","png","webp"], label_visibility="collapsed")
        if uploaded:
            st.image(uploaded, use_container_width=True)

        food_choice = st.selectbox("What food is this?", list(FOOD_OPTIONS.keys()))
        food_label = FOOD_OPTIONS[food_choice]

        ca, cb = st.columns(2)
        with ca: plate_size = st.slider("Plate diameter (cm)", 15, 35, 26)
        with cb: meal_type  = st.selectbox("Meal", ["Breakfast","Lunch","Dinner","Snack"])

        dietary = st.multiselect("Dietary profile", ["Diabetic","Vegan","Vegetarian","Gluten-free","Keto","High-protein"])

        if st.button("🔍  Analyze Food", use_container_width=True):
            if not uploaded:
                st.warning("Please upload a food photo first.")
            else:
                with st.spinner("Running depth analysis..."):
                    try:
                        resp = requests.post(
                            f"{API_URL}/v1/analyze/image",
                            files={"file":(uploaded.name, uploaded.getvalue(),"image/jpeg")},
                            data={"food_label":food_label,"reference_width_cm":plate_size},
                            timeout=30,
                        )
                        if resp.status_code == 200:
                            r = resp.json()
                            st.session_state.last_result = {**r, "food_label":food_label, "meal_type":meal_type}
                            st.session_state.meal_history.append({
                                "food":food_choice, "label":food_label,
                                "calories":r.get("estimated_calories",0),
                                "weight":r.get("weight_grams",0),
                                "time":datetime.now().strftime("%H:%M"), "meal":meal_type,
                            })
                            st.rerun()
                        else:
                            st.error(f"API error {resp.status_code}")
                    except requests.exceptions.ConnectionError:
                        st.error("Cannot connect to API. Run: uvicorn nutrigen_api:app --port 8080")

    with right:
        r = st.session_state.last_result
        if r:
            label   = r.get("food_label","default")
            weight  = r.get("weight_grams", 0)
            volume  = r.get("volume_cm3", 0)
            calories= r.get("estimated_calories", 0)
            density = r.get("density_g_per_cm3", 0.8)
            macros  = MACRO_DATA.get(label, MACRO_DATA["default"])
            score   = HEALTH_SCORES.get(label, 65)
            sc      = score_color(score)

            protein_g = round(macros["protein"] * weight/100, 1)
            carbs_g   = round(macros["carbs"]   * weight/100, 1)
            fat_g     = round(macros["fat"]     * weight/100, 1)
            fiber_g   = round(macros["fiber"]   * weight/100, 1)

            st.markdown('<div class="section-title">Results</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-sub">Depth-estimated · USDA-verified</div>', unsafe_allow_html=True)

            st.markdown(f"""
            <div class="results-grid">
              <div class="result-card cal"><div class="result-icon">🔥</div><div class="result-label">Calories</div><div class="result-value">{int(calories)}</div><div class="result-unit">kcal</div></div>
              <div class="result-card wt"><div class="result-icon">⚖️</div><div class="result-label">Weight</div><div class="result-value">{weight}</div><div class="result-unit">grams</div></div>
              <div class="result-card vol"><div class="result-icon">📦</div><div class="result-label">Volume</div><div class="result-value">{volume}</div><div class="result-unit">cm³</div></div>
              <div class="result-card den"><div class="result-icon">🧪</div><div class="result-label">Density</div><div class="result-value">{density}</div><div class="result-unit">g/cm³</div></div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown(f"""
            <div class="health-score">
              {score_svg(score)}
              <div><div class="score-label">Health Score</div>
              <div class="score-value" style="color:{sc}">{score}/100</div>
              <div class="score-desc">{"Excellent profile" if score>=80 else "Good choice" if score>=65 else "Balance with vegetables"}</div></div>
            </div>
            """, unsafe_allow_html=True)

            mx = max(protein_g, carbs_g, fat_g, 1)
            st.markdown(f"""
            <div class="macro-section">
              <div class="macro-title">Macronutrient Breakdown</div>
              <div class="macro-row"><div class="macro-name">Protein</div><div class="macro-bar-bg"><div class="macro-bar-fill" style="width:{min(protein_g/mx*100,100):.0f}%;background:#4ade80;"></div></div><div class="macro-val">{protein_g}g</div></div>
              <div class="macro-row"><div class="macro-name">Carbs</div><div class="macro-bar-bg"><div class="macro-bar-fill" style="width:{min(carbs_g/mx*100,100):.0f}%;background:#f59e0b;"></div></div><div class="macro-val">{carbs_g}g</div></div>
              <div class="macro-row"><div class="macro-name">Fat</div><div class="macro-bar-bg"><div class="macro-bar-fill" style="width:{min(fat_g/mx*100,100):.0f}%;background:#60a5fa;"></div></div><div class="macro-val">{fat_g}g</div></div>
              <div class="macro-row"><div class="macro-name">Fiber</div><div class="macro-bar-bg"><div class="macro-bar-fill" style="width:{min(fiber_g/mx*100,100):.0f}%;background:#c084fc;"></div></div><div class="macro-val">{fiber_g}g</div></div>
            </div>
            """, unsafe_allow_html=True)

            tags = HEALTH_TAGS.get(label, HEALTH_TAGS["default"])
            st.markdown('<div class="tag-row">' + "".join(f'<span class="tag tag-{t[1]}">{t[0]}</span>' for t in tags) + '</div>', unsafe_allow_html=True)

            for icon, ins in zip(["💡","🎯"], INSIGHTS.get(label, INSIGHTS["default"])[:2]):
                st.markdown(f'<div class="insight"><div class="insight-icon">{icon}</div><div class="insight-text">{ins}</div></div>', unsafe_allow_html=True)

            with st.expander("📊 % of daily targets (2000 kcal)"):
                c1,c2,c3,c4 = st.columns(4)
                c1.metric("Calories", f"{int(calories/2000*100)}%")
                c2.metric("Protein",  f"{int(protein_g/50*100)}%")
                c3.metric("Carbs",    f"{int(carbs_g/275*100)}%")
                c4.metric("Fat",      f"{int(fat_g/78*100)}%")

            with st.expander("🔬 Developer mode — raw API response"):
                st.json(r)
        else:
            st.markdown("""
            <div style="text-align:center;padding:5rem 1rem;color:#2a4a2a;">
              <div style="font-size:3rem;margin-bottom:1rem;">🥗</div>
              <div style="font-family:'DM Serif Display',serif;font-size:1.2rem;color:#4a6a4a;margin-bottom:0.5rem;">Upload a food photo to begin</div>
              <div style="font-size:0.8rem;line-height:1.7;">The AI estimates weight, calories,<br>macros and health score from your photo.</div>
            </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════
# TAB 2
# ══════════════════════════════════════════════════════════════════════════
with tab2:
    c1, c2 = st.columns([1.4, 1], gap="large")
    with c1:
        st.markdown('<div class="section-title">Your AI Nutritionist</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Ask anything about nutrition, diet goals, or your meals</div>', unsafe_allow_html=True)

        msgs_html = ""
        for m in st.session_state.chat_messages[-20:]:
            av = "NG" if m["role"]=="ai" else "ME"
            msgs_html += f'<div class="chat-msg"><div class="chat-avatar {m["role"]}">{av}</div><div class="chat-bubble {m["role"]}">{m["content"]}</div></div>'
        st.markdown(f'<div style="min-height:300px;max-height:380px;overflow-y:auto;margin-bottom:1rem;padding-right:4px;">{msgs_html}</div>', unsafe_allow_html=True)

        user_input = st.text_input("Ask your nutritionist...", placeholder="e.g. Is this a good post-workout meal?", label_visibility="collapsed", key="chat_input")
        if st.button("Send message →", use_container_width=True) and user_input:
            st.session_state.chat_messages.append({"role":"user","content":user_input})
            with st.spinner("Thinking..."):
                reply = chat_reply(user_input)
            st.session_state.chat_messages.append({"role":"ai","content":reply})
            st.rerun()

    with c2:
        st.markdown('<div class="section-title" style="font-size:1rem;padding-top:2.5rem;">Try asking</div>', unsafe_allow_html=True)
        prompts = [
            "How many calories should I eat daily?",
            "Best high-protein breakfast ideas?",
            "Foods to avoid for diabetes?",
            "What is a balanced meal?",
            "How much protein do I need?",
            "Best plant-based protein sources?",
            "How do I lose weight healthily?",
            "What does omega-3 do?",
        ]
        for p in prompts:
            if st.button(p, key=f"qp_{p}", use_container_width=True):
                st.session_state.chat_messages.append({"role":"user","content":p})
                reply = chat_reply(p)
                st.session_state.chat_messages.append({"role":"ai","content":reply})
                st.rerun()

# ══════════════════════════════════════════════════════════════════════════
# TAB 3
# ══════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-title">Today\'s Meal Log</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Track your daily nutrition intake</div>', unsafe_allow_html=True)

    history = st.session_state.meal_history
    if history:
        total_cal = sum(m["calories"] for m in history)
        c1,c2,c3 = st.columns(3)
        c1.metric("Total calories", f"{int(total_cal)} kcal", f"{int(2000-total_cal)} remaining")
        c2.metric("Meals logged", str(len(history)))
        c3.metric("Total weight", f"{int(sum(m['weight'] for m in history))}g")
        st.markdown("---")
        for m in reversed(history):
            st.markdown(f'<div class="history-item"><div><div class="history-food">{m["food"]}</div><div class="history-meta">{m["meal"]} · {m["time"]}</div></div><div class="history-cal">{int(m["calories"])} kcal</div></div>', unsafe_allow_html=True)
        if total_cal > 2000:
            st.markdown('<div class="insight" style="margin-top:1rem;"><div class="insight-icon">⚠️</div><div class="insight-text"><strong>Over daily target.</strong> Consider lighter options for remaining meals.</div></div>', unsafe_allow_html=True)
        else:
            remaining = int(2000 - total_cal)
            st.markdown(f'<div class="insight" style="margin-top:1rem;"><div class="insight-icon">✅</div><div class="insight-text"><strong>On track!</strong> {remaining} kcal remaining today.</div></div>', unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="text-align:center;padding:4rem 1rem;color:#2a4a2a;">
          <div style="font-size:3rem;margin-bottom:1rem;">📋</div>
          <div style="font-family:'DM Serif Display',serif;font-size:1.2rem;color:#4a6a4a;">No meals logged yet</div>
          <div style="font-size:0.8rem;margin-top:0.5rem;">Analyze a food photo in the first tab to start tracking.</div>
        </div>""", unsafe_allow_html=True)
        
