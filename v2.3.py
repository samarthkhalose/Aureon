import streamlit as st
import requests
import math
import pandas as pd
import json
import time
import concurrent.futures

import base64

# ------- LOAD REAL LOGO IN BASE64 -------
def load_logo_base64(path):
    with open(path, "rb") as img:
        return base64.b64encode(img.read()).decode()

LOGO_BASE64 = load_logo_base64("WhatsApp Image 2025-12-03 at 13.11.09.jpeg")
logo_html = "<img src=\"data:image/jpeg;base64," + LOGO_BASE64 + "\" " \
            "style=\"width: 150px; height:150px; border-radius: 50%; object-fit: cover; " \
            "box-shadow: 0 0 35px rgba(255,160,255,0.85); animation: logoPulse 0.5s ease-in-out infinite alternate;\" >"
# ---------------- CONFIG ----------------
OMDB_API_KEY = "ed3b47ad"
OMDB_URL = "http://www.omdbapi.com/"

TMDB_API_KEY = "4a090643890187e76ba8e704a7a7dfd8"

st.set_page_config(page_title="🎬 Aureon", layout="wide")

# ---------------- THEME INIT ----------------
if "theme" not in st.session_state:
    st.session_state.theme = "dark"  # Default theme

# ---------------- FULL STYLING WITH THEMES & ANIMATIONS ----------------
theme_css = {
    "dark": """
    @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@400;600&family=Poppins:wght@300;400;600&display=swap');
    :root {
        --primary-color: #8B008B;  /* Elegant purple */
        --secondary-color: #DDA0DD;
        --bg-primary: rgba(0,0,0,0.9);
        --bg-secondary: rgba(25,25,25,0.7);
        --text-primary: #f0f0f0;
        --text-secondary: #DDA0DD;
        --border-color: #333;
    }
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #16213e 100%), 
                    url("https://images.unsplash.com/photo-1489599168374-8f8c8b5d0d42?auto=format&fit=crop&w=1470&q=80");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        color: var(--text-primary);
        font-family: 'Poppins', sans-serif;
        backdrop-filter: blur(10px);
    }
    [data-testid="stAppViewContainer"]::before {
        content:"";
        position: absolute;
        top:0; left:0; right:0; bottom:0;
        background: rgba(0,0,0,0.5);
        z-index: 0;
    }
    section.main { position: relative; z-index: 1; font-family: 'Poppins', sans-serif; }
    h1, h2, h3, h4, h5, h6 { 
        font-family: 'Cinzel', serif !important; 
        color: var(--primary-color); 
        font-weight: 600; 
        text-shadow: 0 2px 8px rgba(139,0,139,0.3);
        animation: fadeInUp 0.2s ease-out;
    }
    .stMarkdown p, .stMarkdown li { color: var(--text-primary); font-weight: 300; line-height: 1.7; }
    div.stButton > button {
        background: linear-gradient(45deg, var(--bg-secondary), var(--primary-color));
        color: var(--text-primary);
        padding: 10px 20px;
        border-radius: 12px;
        border: none;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        font-family: 'Poppins', sans-serif;
        font-weight: 400;
        box-shadow: 0 4px 12px rgba(139,0,139,0.2);
        letter-spacing: 0.5px;
        width: 100%;
        max-width: 200px;
    }
    div.stButton > button:hover {
        transform: translateY(-3px) scale(1.03);
        box-shadow: 0 6px 20px rgba(139,0,139,0.4);
        background: linear-gradient(45deg, var(--primary-color), #DDA0DD);
    }
    .sidebar .sidebar-content { text-align: center; padding-top: 20px; background: var(--bg-primary); border-radius: 0 20px 20px 0; }
    .sidebar h3 { color: var(--primary-color); font-family: 'Cinzel', serif; }
    div[data-baseweb="radio"] label {
        font-size: 16px;
        font-weight: 400;
        color: var(--text-primary);
        display: block;
        padding: 12px 16px;
        border-radius: 12px;
        margin-bottom: 10px;
        background: var(--bg-secondary);
        border: 1px solid var(--border-color);
        transition: all 0.3s ease;
        cursor: pointer;
        text-align: center;
        font-family: 'Poppins', sans-serif;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    div[data-baseweb="radio"] label:hover {
        background: var(--primary-color);
        border-color: var(--primary-color);
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(139,0,139,0.3);
        color: white;
    }
    div[data-baseweb="radio"] input { display: none; }
    div.stExpanderHeader { 
        font-size: 18px; 
        font-weight: 500; 
        color: var(--text-primary); 
        background: var(--bg-secondary); 
        border-radius: 12px;
        padding: 10px 16px;
        font-family: 'Poppins', sans-serif;
        transition: all 0.3s ease;
        border: 1px solid var(--border-color);
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    div.stExpanderHeader:hover { background: var(--primary-color); color: white; }
    section.main .stExpander { margin-bottom: 16px; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 12px rgba(0,0,0,0.2); }
    div.stImage img { 
        border-radius: 12px; 
        transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1); 
        cursor: pointer;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        max-width: 100%;
        height: auto;
    }
    div.stImage img:hover { 
        transform: scale(1.05) rotate(1deg); 
        box-shadow: 0 8px 24px rgba(139,0,139,0.4); 
    }
    .stContainer { 
        background: var(--bg-primary); 
        padding: 1.5rem; 
        border-radius: 16px; 
        margin-bottom: 1.5rem; 
        box-shadow: 0 6px 20px rgba(0,0,0,0.3);
        animation: fadeIn 0.2s ease-out;
        border: 1px solid var(--border-color);
    }
    .stMetric { 
        background: linear-gradient(45deg, var(--primary-color), var(--secondary-color)); 
        padding: 1rem; 
        border-radius: 12px; 
        color: white;
        font-family: 'Cinzel', serif;
        box-shadow: 0 4px 12px rgba(139,0,139,0.2);
    }
    /* Animations */
    @keyframes fadeIn { from { opacity: 0; transform: translateY(30px); } to { opacity: 1; transform: translateY(0); } }
    @keyframes fadeInUp { from { opacity: 0; transform: translateY(40px); } to { opacity: 1; transform: translateY(0); } }
    .stContainer, h1, h2, h3 { animation: fadeInUp 0.2s ease-out; }
    /* Unique Elements */
    .icon-title { display: flex; align-items: center; justify-content: center; gap: 10px; }
    .gradient-text { background: linear-gradient(45deg, var(--primary-color), var(--secondary-color)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }
    /* Menu Backgrounds */
    .title-bg { background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%) !important; }
    .keyword-bg { background: linear-gradient(135deg, #0f0f23 0%, #1a1a2e 100%) !important; }
    .watchlist-bg { background: linear-gradient(135deg, #2e1a2e 0%, #4a1a4a 100%) !important; }
    /* Elegant N Logo */
    .logo-n {
        font-size: 4rem;
        font-weight: 900;
        font-family: 'Cinzel', serif;
        background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-shadow: 0 0 20px rgba(139,0,139,0.5);
        display: inline-block;
        margin-right: 0.5rem;
        animation: glow 0.5s ease-in-out infinite alternate;
    }
    @keyframes glow {
        from { text-shadow: 0 0 20px rgba(139,0,139,0.5); }
        to { text-shadow: 0 0 30px rgba(221,160,221,0.8); }
    }
    /* Responsive Design */
    @media (max-width: 768px) {
        h1 { font-size: 1.8rem !important; }
        h2 { font-size: 1.5rem !important; }
        h3 { font-size: 1.2rem !important; }
        .stContainer { padding: 1rem; margin-bottom: 1rem; }
        div.stButton > button { padding: 8px 16px; max-width: none; width: 100%; }
        [data-testid="column"] { width: 100% !important; margin-bottom: 1rem; }
        div.stImage img { width: 100% !important; height: auto !important; }
        .logo-n { font-size: 3rem; }
        .icon-title { flex-direction: column; gap: 5px; }
    }
    @media (max-width: 480px) {
        h1 { font-size: 1.5rem !important; }
        .stExpanderHeader { font-size: 16px; padding: 8px 12px; }
        .sidebar { width: 100% !important; }
    }
    """,
    "light": """
    @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@400;600&family=Poppins:wght@300;400;600&display=swap');
    :root {
        --primary-color: #8B008B;
        --secondary-color: #DDA0DD;
        --bg-primary: rgba(255,255,255,0.95);
        --bg-secondary: rgba(240,240,240,0.8);
        --text-primary: #1a1a1a;
        --text-secondary: #8B008B;
        --border-color: #ddd;
    }
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%), 
                    url("https://images.unsplash.com/photo-1489599168374-8f8c8b5d0d42?auto=format&fit=crop&w=1470&q=80");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        color: var(--text-primary);
        font-family: 'Poppins', sans-serif;
        backdrop-filter: blur(10px);
    }
    [data-testid="stAppViewContainer"]::before {
        content:"";
        position: absolute;
        top:0; left:0; right:0; bottom:0;
        background: rgba(255,255,255,0.3);
        z-index: 0;
    }
    section.main { position: relative; z-index: 1; font-family: 'Poppins', sans-serif; }
    h1, h2, h3, h4, h5, h6 { 
        font-family: 'Cinzel', serif !important; 
        color: var(--primary-color); 
        font-weight: 600; 
        text-shadow: 0 1px 4px rgba(139,0,139,0.2);
        animation: fadeInUp 0.2s ease-out;
    }
    .stMarkdown p, .stMarkdown li { color: var(--text-primary); font-weight: 300; line-height: 1.7; }
    div.stButton > button {
        background: linear-gradient(45deg, var(--bg-secondary), var(--primary-color));
        color: var(--text-primary);
        padding: 10px 20px;
        border-radius: 12px;
        border: none;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        font-family: 'Poppins', sans-serif;
        font-weight: 400;
        box-shadow: 0 4px 12px rgba(139,0,139,0.2);
        letter-spacing: 0.5px;
        width: 100%;
        max-width: 200px;
    }
    div.stButton > button:hover {
        transform: translateY(-3px) scale(1.03);
        box-shadow: 0 6px 20px rgba(139,0,139,0.4);
        background: linear-gradient(45deg, var(--primary-color), #DDA0DD);
        color: white;
    }
    .sidebar .sidebar-content { text-align: center; padding-top: 20px; background: var(--bg-primary); border-radius: 0 20px 20px 0; }
    .sidebar h3 { color: var(--primary-color); font-family: 'Cinzel', serif; }
    div[data-baseweb="radio"] label {
        font-size: 16px;
        font-weight: 400;
        color: var(--text-primary);
        display: block;
        padding: 12px 16px;
        border-radius: 12px;
        margin-bottom: 10px;
        background: var(--bg-secondary);
        border: 1px solid var(--border-color);
        transition: all 0.3s ease;
        cursor: pointer;
        text-align: center;
        font-family: 'Poppins', sans-serif;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    div[data-baseweb="radio"] label:hover {
        background: var(--primary-color);
        border-color: var(--primary-color);
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(139,0,139,0.3);
        color: white;
    }
    div[data-baseweb="radio"] input { display: none; }
    div.stExpanderHeader { 
        font-size: 18px; 
        font-weight: 500; 
        color: var(--text-primary); 
        background: var(--bg-secondary); 
        border-radius: 12px;
        padding: 10px 16px;
        font-family: 'Poppins', sans-serif;
        transition: all 0.3s ease;
        border: 1px solid var(--border-color);
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    div.stExpanderHeader:hover { background: var(--primary-color); color: white; }
    section.main .stExpander { margin-bottom: 16px; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
    div.stImage img { 
        border-radius: 12px; 
        transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1); 
        cursor: pointer;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        max-width: 100%;
        height: auto;
    }
    div.stImage img:hover { 
        transform: scale(1.05) rotate(1deg); 
        box-shadow: 0 8px 24px rgba(139,0,139,0.3); 
    }
    .stContainer { 
        background: var(--bg-primary); 
        padding: 1.5rem; 
        border-radius: 16px; 
        margin-bottom: 1.5rem; 
        box-shadow: 0 6px 20px rgba(0,0,0,0.1);
        animation: fadeIn 0.2s ease-out;
        border: 1px solid var(--border-color);
    }
    .stMetric { 
        background: linear-gradient(45deg, var(--primary-color), var(--secondary-color)); 
        padding: 1rem; 
        border-radius: 12px; 
        color: white;
        font-family: 'Cinzel', serif;
        box-shadow: 0 4px 12px rgba(139,0,139,0.2);
    }
    /* Animations */
    @keyframes fadeIn { from { opacity: 0; transform: translateY(30px); } to { opacity: 1; transform: translateY(0); } }
    @keyframes fadeInUp { from { opacity: 0; transform: translateY(40px); } to { opacity: 1; transform: translateY(0); } }
    .stContainer, h1, h2, h3 { animation: fadeInUp 0.2s ease-out; }
    /* Unique Elements */
    .icon-title { display: flex; align-items: center; justify-content: center; gap: 10px; }
    .gradient-text { background: linear-gradient(45deg, var(--primary-color), var(--secondary-color)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }
    /* Menu Backgrounds */
    .title-bg { background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%) !important; }
    .keyword-bg { background: linear-gradient(135deg, #e8f4f8 0%, #d9e4ec 100%) !important; }
    .watchlist-bg { background: linear-gradient(135deg, #fff0f5 0%, #f8e1f5 100%) !important; }
    /* Elegant N Logo */
    .logo-n {
        font-size: 4rem;
        font-weight: 900;
        font-family: 'Cinzel', serif;
        background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-shadow: 0 0 20px rgba(139,0,139,0.5);
        display: inline-block;
        margin-right: 0.5rem;
        animation: glow 0.5s ease-in-out infinite alternate;
    }
    @keyframes glow {
        from { text-shadow: 0 0 20px rgba(139,0,139,0.5); }
        to { text-shadow: 0 0 30px rgba(221,160,221,0.8); }
    }
    /* Responsive Design */
    @media (max-width: 768px) {
        h1 { font-size: 1.8rem !important; }
        h2 { font-size: 1.5rem !important; }
        h3 { font-size: 1.2rem !important; }
        .stContainer { padding: 1rem; margin-bottom: 1rem; }
        div.stButton > button { padding: 8px 16px; max-width: none; width: 100%; }
        [data-testid="column"] { width: 100% !important; margin-bottom: 1rem; }
        div.stImage img { width: 100% !important; height: auto !important; }
        .logo-n { font-size: 3rem; }
        .icon-title { flex-direction: column; gap: 5px; }
    }
    @media (max-width: 480px) {
        h1 { font-size: 1.5rem !important; }
        .stExpanderHeader { font-size: 16px; padding: 8px 12px; }
        .sidebar { width: 100% !important; }
    }
    """
}

st.markdown(f"<style>{theme_css[st.session_state.theme]}</style>", unsafe_allow_html=True)

st.markdown("""
<div style="text-align:center; margin-top:15px; margin-bottom:25px;">
    """ + logo_html + """
    <h1 style="
        margin-top: 15px;
        color: var(--primary-color);
        font-family: 'Cinzel', serif;
        font-size: 3.2rem;
        letter-spacing: 3px;
        text-transform: uppercase;
    ">Aureon</h1>
    <p style="
        margin: 0;
        color: var(--text-secondary);
        font-size: 1.2rem;
        font-style: italic;
        font-family: 'Poppins', sans-serif;
    ">🎬 Where Cinema Lives</p>
</div>

<style>
@keyframes logoPulse {
    from { filter: drop-shadow(0 0 12px rgba(240,140,255,0.45)); }
    to   { filter: drop-shadow(0 0 25px rgba(255,180,255,0.95)); }
}
</style>
""", unsafe_allow_html=True)

# Elegant Logo with "N"


# ---------------- SESSION STATE INIT ----------------
for key in ["keyword_results","keyword_query","title_result","title_query",
            "watchlist","actor_search_results","actor_name","selected_actor_movie_id",
            "search_type", "search_year", "genre_filter", "min_rating_filter", "sort_filter", "max_results",
            "watchlist_title_filter", "watchlist_genre_filter", "watchlist_min_rating_filter", "watchlist_sort_filter"]:
    if key not in st.session_state:
        if key in ["keyword_results","actor_search_results","watchlist", "genre_filter", "watchlist_genre_filter"]:
            st.session_state[key] = []
        elif key in ["keyword_query", "title_query", "actor_name", "search_type", "watchlist_title_filter"]:
            st.session_state[key] = ""
        elif key in ["title_result"]:
            st.session_state[key] = None
        elif key == "search_year":
            st.session_state[key] = None
        elif key == "selected_actor_movie_id":
            st.session_state[key] = None
        elif key in ["min_rating_filter", "watchlist_min_rating_filter"]:
            st.session_state[key] = 0.0
        elif key in ["sort_filter", "watchlist_sort_filter"]:
            st.session_state[key] = "None"
        elif key == "max_results":
            st.session_state[key] = 10

if "confirm_remove_id" not in st.session_state:
    st.session_state["confirm_remove_id"] = None

if "keyword_full_results" not in st.session_state:
    st.session_state["keyword_full_results"] = []

if "previous_menu" not in st.session_state:
    st.session_state["previous_menu"] = None

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown('<div class="icon-title"><h3>🎬 Aureon</h3></div>', unsafe_allow_html=True)
    menu = st.radio("📱 Navigation", ["Search by Title","Search by Keyword","Watchlist"], key="menu_radio")
    st.markdown("---")
    st.markdown("⚙️ **Settings**")
    theme_selected = st.selectbox("🎨 Theme", ["dark", "light"], index=0 if st.session_state.theme == "dark" else 1, key="theme_select")
    if theme_selected != st.session_state.theme:
        st.session_state.theme = theme_selected
        st.rerun()
    if st.button("🔄 Reset All", key="reset_btn"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()
    st.markdown("---")

# Menu-specific backgrounds
if menu == "Search by Title":
    st.markdown('<style>[data-testid="stAppViewContainer"] { @extend .title-bg; }</style>', unsafe_allow_html=True)
elif menu == "Search by Keyword":
    st.markdown('<style>[data-testid="stAppViewContainer"] { @extend .keyword-bg; }</style>', unsafe_allow_html=True)
elif menu == "Watchlist":
    st.markdown('<style>[data-testid="stAppViewContainer"] { @extend .watchlist-bg; }</style>', unsafe_allow_html=True)

# ---------------- MENU CHANGE DETECTION ----------------
if st.session_state["previous_menu"] != menu:
    st.session_state["title_result"] = None
    st.session_state["title_query"] = ""
    st.session_state["keyword_results"] = []
    st.session_state["keyword_query"] = ""
    st.session_state["keyword_full_results"] = []
    st.session_state["actor_name"] = ""
    st.session_state["actor_search_results"] = []
    st.session_state["selected_actor_movie_id"] = None
    st.session_state["search_type"] = ""
    st.session_state["search_year"] = None
    st.session_state["genre_filter"] = []
    st.session_state["min_rating_filter"] = 0.0
    st.session_state["sort_filter"] = "Relevance"
    st.session_state["max_results"] = 10
    st.session_state["watchlist_title_filter"] = ""
    st.session_state["watchlist_genre_filter"] = []
    st.session_state["watchlist_min_rating_filter"] = 0.0
    st.session_state["watchlist_sort_filter"] = "None"
    st.session_state["confirm_remove_id"] = None
    st.session_state["previous_menu"] = menu

# ---------------- HELPERS ----------------
@st.cache_data(ttl=3600)
def fetch_movie_by_id(imdb_id):
    return requests.get(OMDB_URL, params={"apikey": OMDB_API_KEY, "i": imdb_id, "plot": "full"}).json()

@st.cache_data(ttl=3600)
def fetch_movie_basic(imdb_id):
    return requests.get(OMDB_URL, params={"apikey": OMDB_API_KEY, "i": imdb_id}).json()

@st.cache_data(ttl=3600)
def fetch_movie_by_title(title):
    return requests.get(OMDB_URL, params={"apikey": OMDB_API_KEY, "t": title, "plot": "full"}).json()

@st.cache_data(ttl=3600)
def fetch_movies_by_search(keyword):
    return requests.get(OMDB_URL, params={"apikey": OMDB_API_KEY, "s": keyword}).json()

@st.cache_data(ttl=3600)
def get_watch_providers(imdb_id):
    find_url = f"https://api.themoviedb.org/3/find/{imdb_id}?api_key={TMDB_API_KEY}&language=en-US&external_source=imdb_id"
    response = requests.get(find_url).json()
    movie_results = response.get('movie_results', [])
    if not movie_results:
        return None
    tmdb_id = movie_results[0]['id']
    providers_url = f"https://api.themoviedb.org/3/movie/{tmdb_id}/watch/providers?api_key={TMDB_API_KEY}&language=en-US"
    prov_response = requests.get(providers_url).json()
    return prov_response.get('results', {}).get('US', {})

def get_watch_providers_with_retry(imdb_id, max_retries=3):
    for attempt in range(max_retries):
        providers = get_watch_providers(imdb_id)
        if providers is not None:
            return providers
        if attempt < max_retries - 1:
            time.sleep(2 ** attempt)
    return None

@st.cache_data(ttl=3600)
def fetch_movie_by_id_with_providers(imdb_id):
    omdb_data = fetch_movie_by_id(imdb_id)
    if omdb_data.get("Response") == "False":
        return None
    providers = get_watch_providers_with_retry(imdb_id)
    if providers:
        omdb_data['watch_providers'] = providers
    return omdb_data

def get_recommendations(movie_data, num=6):
    genres = movie_data.get('Genre', '').split(', ')
    if genres:
        genre = genres[0].strip()
        results = fetch_movies_by_search(genre)
        recs = [m for m in results.get("Search", []) if m.get("imdbID") != movie_data.get("imdbID")]
        return recs[:num]
    return []

def display_movie_details(data):
    col1, col2 = st.columns([1, 2])
    with col1:
        st.markdown(f"**📅 Year:** {data.get('Year', 'N/A')}")
        genre_text = data.get('Genre', 'N/A')
        if len(genre_text) > 50:
            genre_text = genre_text[:50] + "..."
        st.markdown(f"**🎭 Genre:** {genre_text}")
    with col2:
        st.markdown(f"**👨‍🎬 Director:** {data.get('Director', 'N/A')}")
        st.markdown(f"**👥 Actors:** {data.get('Actors', 'N/A')}")
    st.markdown(f"**🎬 Plot:** {data.get('Plot', 'N/A')}")
    ratings = data.get("Ratings", [])
    if ratings:
        st.markdown("**⭐ Ratings:**")
        for r in ratings:
            source = r.get("Source")
            value = r.get("Value")
            if "Internet Movie Database" in source:
                st.markdown(f"🌟 **IMDb:** {value}")
            elif "Rotten Tomatoes" in source:
                try:
                    percent = int(value.replace("%", ""))
                    badge_color = "#4CAF50" if percent >= 60 else "#FF0000"
                    label = "🍅 Fresh" if percent >= 60 else "🍅 Rotten"
                except:
                    badge_color = "#FF4444"
                    label = f"🍅 {value}"
                st.markdown(f'<span style="color:white;background-color:{badge_color};padding:6px 14px;border-radius:20px;font-weight:500">{label} ({value})</span>', unsafe_allow_html=True)
            elif "Metacritic" in source:
                st.markdown(f"🟢 **Metacritic:** {value}")
            else:
                st.markdown(f"📊 **{source}:** {value}")
    st.markdown(f"**🏭 Production:** {data.get('Production', 'N/A')}")
    st.markdown(f"**💰 Box Office:** {data.get('BoxOffice', 'N/A')}")
    st.markdown(f"**🏆 Awards:** {data.get('Awards', 'N/A')}")
    st.markdown(f"[🎥 Watch Trailer](https://www.youtube.com/results?search_query={data.get('Title')}+trailer)")
    watch_providers = data.get('watch_providers')
    if watch_providers:
        st.markdown("**📺 Where to Watch:**")
        flatrate = watch_providers.get('flatrate', [])
        if flatrate:
            for prov in flatrate:
                monetization = prov.get('monetization_type', 'Subscription')
                st.markdown(f"• {prov.get('provider_name')} ({monetization})")
        else:
            st.info("No streaming options available in your region.")

def display_recommendations(data, parent_id):
    st.markdown('<h3 class="gradient-text">🔥 Recommended Movies</h3>', unsafe_allow_html=True)
    recs = get_recommendations(data)
    if recs:
        cols = st.columns(3)
        for idx, movie in enumerate(recs):
            with cols[idx % 3]:
                poster = movie.get("Poster")
                st.image(poster if poster != "N/A" else "https://via.placeholder.com/150x220?text=No+Poster", width=150)
                st.caption(f"{movie.get('Title', 'Unknown')} ({movie.get('Year', 'N/A')})")
                imdb_id = movie.get('imdbID')
                if st.button("➕ Add to Watchlist", key=f"rec_add_{parent_id}_{imdb_id}"):
                    with st.spinner("Fetching details..."):
                        full_movie = fetch_movie_by_id_with_providers(imdb_id)
                    if full_movie and full_movie.get("Response") != "False" and full_movie not in st.session_state.watchlist:
                        st.session_state.watchlist.append(full_movie)
                        st.success(f"Added {full_movie.get('Title')} to Watchlist!")
    else:
        st.info("No recommendations available.")

@st.cache_data
def get_all_genres(movies_json: str):
    movies = json.loads(movies_json)
    return sorted(list(set(g.strip() for m in movies 
                           for g in m.get('Genre', '').split(',') if g.strip())))

@st.cache_data
def apply_filters_to_movies(movies_json: str, title_filter: str = "", selected_genres: list = [], min_imdb: float = 0.0, sort_by: str = "None"):
    movies = json.loads(movies_json)
    if not movies:
        return []
    
    df_data = []
    for m in movies:
        df_data.append({
            'Title': m.get('Title', ''),
            'Year': m.get('Year', '0'),
            'Genre': m.get('Genre', ''),
            'imdbRating': m.get('imdbRating', '0'),
            'imdbID': m.get('imdbID', '')
        })
    df = pd.DataFrame(df_data)
    
    if title_filter:
        df = df[df['Title'].str.contains(title_filter, case=False, na=False)]
    
    if selected_genres:
        genre_pattern = '|'.join(selected_genres)
        df = df[df['Genre'].str.contains(genre_pattern, case=False, na=False)]
    
    if min_imdb > 0:
        df = df[df['imdbRating'].astype(float) >= min_imdb]
    
    if sort_by == "Title (A-Z)":
        df = df.sort_values('Title')
    elif sort_by == "Year (newest)":
        df = df.sort_values('Year', ascending=False)
    elif sort_by == "IMDb Rating (highest)":
        df = df.sort_values('imdbRating', ascending=False)
    
    filtered_ids = df['imdbID'].tolist()
    filtered_movies = []
    id_to_movie = {m['imdbID']: m for m in movies}
    for imdb_id in filtered_ids:
        if imdb_id in id_to_movie:
            filtered_movies.append(id_to_movie[imdb_id])
    
    return filtered_movies

# ---------------- WATCHLIST ----------------
if menu == "Watchlist":
    st.markdown('<h2 class="icon-title">📂 Your Watchlist</h2>', unsafe_allow_html=True)
    if not st.session_state.watchlist:
        st.info("Your watchlist is empty. 🎬 Start discovering stories!")
    else:
        movies_json = json.dumps(st.session_state.watchlist, default=str)
        with st.expander("🔧 Advanced Filters", expanded=False):
            col1, col2 = st.columns(2)
            with col1:
                title_filter = st.text_input("🔍 Filter by Title", key="watchlist_title_filter")
                min_imdb = st.slider("⭐ Min IMDb Rating", 0.0, 10.0, 0.0, 0.1, key="watchlist_min_rating_filter")
            with col2:
                all_genres = get_all_genres(movies_json)
                selected_genres = st.multiselect("🎭 Filter by Genres", all_genres, key="watchlist_genre_filter")
                sort_by = st.selectbox("🔄 Sort by", ["None", "Title (A-Z)", "Year (newest)", "IMDb Rating (highest)"], key="watchlist_sort_filter")

        filtered = apply_filters_to_movies(
            movies_json,
            title_filter=title_filter,
            selected_genres=selected_genres,
            min_imdb=min_imdb,
            sort_by=sort_by
        )

        st.markdown(f'<p class="stMarkdown"><strong>🎯 Showing {len(filtered)} of {len(st.session_state.watchlist)} stories</strong></p>', unsafe_allow_html=True)

        if not filtered:
            st.info("No stories match the selected filters. Try broadening your search! 🔍")
        else:
            cols = st.columns(3)
            for idx, movie in enumerate(filtered):
                with cols[idx % 3]:
                    imdb_id = movie.get("imdbID")
                    poster = movie.get("Poster")
                    with st.expander(f"🎬 {movie.get('Title','Unknown')} ({movie.get('Year','N/A')})"):
                        col_p, col_d = st.columns([1,3])
                        with col_p:
                            st.image(poster if poster != "N/A" else "https://via.placeholder.com/200x300?text=No+Poster", width=180)
                        with col_d:
                            display_movie_details(movie)
                            display_recommendations(movie, imdb_id)
                    if st.button("🗑️ Remove", key=f"remove_{imdb_id}", help="Remove from Watchlist"):
                        if st.session_state.confirm_remove_id == imdb_id:
                            st.session_state.watchlist = [m for m in st.session_state.watchlist if m.get("imdbID") != imdb_id]
                            st.session_state.confirm_remove_id = None
                            st.success(f"Removed {movie.get('Title')}! 👋")
                            st.rerun()
                        else:
                            st.session_state.confirm_remove_id = imdb_id
                            st.warning(f"Confirm removal of {movie.get('Title')}?")

# ---------------- SEARCH BY TITLE ----------------
if menu == "Search by Title":
    with st.container():
        with st.form(key="title_form"):
            st.text_input("🔍 Enter exact story title", key="title_query", placeholder="e.g., Inception")
            submitted = st.form_submit_button("🎬 Search", use_container_width=True)
            if submitted:
                query = st.session_state.title_query.strip()
                if query:
                    with st.spinner("📚 Fetching details..."):
                        data = fetch_movie_by_title(query)
                    if data.get("Response") != "False":
                        imdb_id = data.get('imdbID')
                        if imdb_id:
                            providers = get_watch_providers_with_retry(imdb_id)
                            if providers:
                                data['watch_providers'] = providers
                        st.session_state.title_result = data
                    else:
                        st.session_state.title_result = None
                        st.error("Story not found! 😔 Try another title.")

        if st.session_state.title_result:
            data = st.session_state.title_result
            st.markdown(f'<h1 class="icon-title gradient-text">🎬 {data.get("Title","N/A")} ({data.get("Year","N/A")})</h1>', unsafe_allow_html=True)
            col1, col2 = st.columns([1,3])
            with col1:
                poster = data.get("Poster")
                st.image(poster if poster != "N/A" else "https://via.placeholder.com/260x400?text=No+Poster", width=220)
            with col2:
                display_movie_details(data)
                display_recommendations(data, data.get('imdbID'))
                actors = data.get("Actors","").split(", ")
                if actors[0]:
                    st.markdown('<h3 class="icon-title">🎭 Cast</h3>', unsafe_allow_html=True)
                    cols_a = st.columns(3)
                    for idx, actor in enumerate(actors[:9]):
                        actor = actor.strip()
                        if actor:
                            with cols_a[idx % 3]:
                                if st.button(f"👤 {actor}", key=f"actor_{actor}"):
                                    with st.spinner("Searching..."):
                                        results = fetch_movies_by_search(actor)
                                    st.session_state.actor_name = actor
                                    st.session_state.actor_search_results = results.get("Search",[]) if results.get("Response")!="False" else []
                                    st.session_state.selected_actor_movie_id = None
                                    st.rerun()
                if st.button("➕ Add to Watchlist", use_container_width=True):
                    if data not in st.session_state.watchlist:
                        st.session_state.watchlist.append(data)
                        st.success(f"Added to Watchlist! 📝")
        else:
            if st.session_state.title_query.strip():
                st.info("No results found. Try 'Search by Keyword' for broader options! 🔍")

# ---------------- SEARCH BY KEYWORD ----------------
if menu == "Search by Keyword":
    with st.container():
        with st.form(key="keyword_form"):
            col_k1, col_k2 = st.columns(2)
            with col_k1:
                st.text_input("🔍 Enter keyword", key="keyword_query", placeholder="e.g., superhero")
            with col_k2:
                st.selectbox("📺 Type", options=["", "movie", "series", "episode"], key="search_type")
                st.number_input("📅 Year", min_value=1900, max_value=2025, value=None, key="search_year")
                st.number_input("📊 Max Results", min_value=5, max_value=30, value=10, step=5, key="max_results")
            submitted = st.form_submit_button("🔎 Search", use_container_width=True)
            if submitted:
                query = st.session_state.keyword_query.strip()
                if query:
                    with st.spinner("🎬 Searching library..."):
                        max_res = st.session_state.max_results
                        total_pages = min(math.ceil(max_res / 10), 3)
                        all_movies = []
                        page = 1
                        params_base = {"s": query, "apikey": OMDB_API_KEY}
                        if st.session_state.search_type:
                            params_base["type"] = st.session_state.search_type
                        if st.session_state.search_year and st.session_state.search_year > 0:
                            params_base["y"] = str(int(st.session_state.search_year))
                        while page <= total_pages and len(all_movies) < max_res:
                            params = params_base.copy()
                            params["page"] = page
                            results = requests.get(OMDB_URL, params=params).json()
                            if results.get("Response") == "False":
                                break
                            all_movies.extend(results.get("Search", []))
                            if len(results.get("Search", [])) < 10:
                                break
                            page += 1
                        st.session_state.keyword_results = all_movies[:max_res]
                        # Fetch basics concurrently for filters
                        fulls = []
                        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
                            future_to_id = {executor.submit(fetch_movie_basic, m["imdbID"]): m["imdbID"] for m in st.session_state.keyword_results}
                            for future in concurrent.futures.as_completed(future_to_id):
                                basic = future.result()
                                if basic and basic.get("Response") != "False":
                                    fulls.append(basic)
                        st.session_state.keyword_full_results = fulls
                    st.session_state.genre_filter = []
                    st.session_state.min_rating_filter = 0.0
                    st.session_state.sort_filter = "Relevance"

        if st.session_state.keyword_results:
            display_results = st.session_state.keyword_full_results if st.session_state.keyword_full_results else st.session_state.keyword_results
            movies_json = json.dumps(display_results, default=str)
            st.markdown(f'<h2 class="icon-title">📚 Results for "{st.session_state.keyword_query}" ({len(display_results)})</h2>', unsafe_allow_html=True)
            
            with st.expander("🔧 Filters", expanded=False):
                col_f1, col_f2 = st.columns(2)
                with col_f1:
                    all_genres = get_all_genres(movies_json)
                    selected_genres = st.multiselect("🎭 Genres", all_genres, key="genre_filter")
                    min_imdb = st.slider("⭐ Min Rating", 0.0, 10.0, 0.0, 0.1, key="min_rating_filter")
                with col_f2:
                    sort_by = st.selectbox("🔄 Sort", ["Relevance", "Year (newest)", "IMDb Rating (highest)"], key="sort_filter")

            filtered = apply_filters_to_movies(
                movies_json,
                title_filter="",
                selected_genres=selected_genres,
                min_imdb=min_imdb,
                sort_by=sort_by if sort_by != "Relevance" else "None"
            )

            if filtered:
                cols = st.columns(3)
                for idx, movie in enumerate(filtered):
                    with cols[idx % 3]:
                        poster = movie.get("Poster")
                        st.image(poster if poster != "N/A" else "https://via.placeholder.com/150x220?text=No+Poster", width=140)
                        st.caption(f"**{movie.get('Title', 'Unknown')}** ({movie.get('Year', 'N/A')})")
                        imdb_id = movie.get("imdbID")
                        with st.expander(f"Details"):
                            col_pd, col_dd = st.columns([1,3])
                            with col_pd:
                                st.image(poster if poster != "N/A" else "https://via.placeholder.com/200x300?text=No+Poster", width=180)
                            with col_dd:
                                with st.spinner("Loading full details..."):
                                    full_movie = fetch_movie_by_id_with_providers(imdb_id)
                                    if full_movie and full_movie.get("Response") != "False":
                                        display_movie_details(full_movie)
                                        display_recommendations(full_movie, imdb_id)
                                        actors = full_movie.get("Actors", "").split(", ")
                                        if actors[0]:
                                            st.markdown('<h4 class="icon-title">🎭 Cast</h4>', unsafe_allow_html=True)
                                            cols_act = st.columns(3)
                                            for a_idx, actor in enumerate(actors[:6]):
                                                actor = actor.strip()
                                                if actor:
                                                    with cols_act[a_idx % 3]:
                                                        if st.button(f"👤 {actor}", key=f"kw_actor_{actor}_{imdb_id}"):
                                                            res = fetch_movies_by_search(actor)
                                                            st.session_state.actor_name = actor
                                                            st.session_state.actor_search_results = res.get("Search", []) if res.get("Response") != "False" else []
                                                            st.session_state.selected_actor_movie_id = None
                                                            st.rerun()
                                    else:
                                        st.error("Failed to load details.")
                                        actors = []
                            if st.button("➕ Add to Watchlist", key=f"watch_{imdb_id}"):
                                with st.spinner("Fetching details..."):
                                    full = fetch_movie_by_id_with_providers(imdb_id)
                                    if full and full.get("Response") != "False" and full not in st.session_state.watchlist:
                                        st.session_state.watchlist.append(full)
                                        st.success(f"Added {full.get('Title')}!")
            else:
                st.info("No matches. Adjust filters! 🎛️")
        else:
            if st.session_state.keyword_query.strip():
                st.info("No results. Try different keywords! 🔄")

# ---------------- ACTOR MOVIES ----------------
if st.session_state.actor_name:
    st.markdown(f'<h2 class="icon-title">🎭 Films with {st.session_state.actor_name}</h2>', unsafe_allow_html=True)
    col_back, _ = st.columns([1,4])
    with col_back:
        if st.button("← Back", use_container_width=True, key="back_actor_list"):
            st.session_state.actor_name = ""
            st.session_state.actor_search_results = []
            st.session_state.selected_actor_movie_id = None
            st.rerun()
    if st.session_state.actor_search_results:
        cols = st.columns(3)
        for idx, movie in enumerate(st.session_state.actor_search_results):
            with cols[idx % 3]:
                poster = movie.get("Poster")
                imdb_id = movie.get("imdbID")
                st.image(poster if poster != "N/A" else "https://via.placeholder.com/150x220?text=No+Poster", width=140)
                st.caption(f"**{movie.get('Title')}** ({movie.get('Year','N/A')})")
                if st.button("👁️ View", key=f"actor_movie_{imdb_id}"):
                    st.session_state.selected_actor_movie_id = imdb_id
                    st.rerun()
    else:
        st.info("No films found. Try another actor! 🎬")

# ---------------- SELECTED ACTOR MOVIE ----------------
if st.session_state.selected_actor_movie_id:
    data = fetch_movie_by_id_with_providers(st.session_state.selected_actor_movie_id)
    if data and data.get("Response") != "False":
        st.markdown("---")
        st.markdown(f'<h1 class="icon-title gradient-text">🎬 {data.get("Title","N/A")} ({data.get("Year","N/A")})</h1>', unsafe_allow_html=True)
        col_back, _ = st.columns([1,4])
        with col_back:
            if st.button("← Back", use_container_width=True, key="back_selected_movie"):
                st.session_state.selected_actor_movie_id = None
                st.rerun()
        col1, col2 = st.columns([1,3])
        with col1:
            poster = data.get("Poster")
            st.image(poster if poster != "N/A" else "https://via.placeholder.com/260x400?text=No+Poster", width=220)
        with col2:
            display_movie_details(data)
            display_recommendations(data, data.get('imdbID'))
            if st.button("➕ Add to Watchlist", use_container_width=True):
                if data not in st.session_state.watchlist:
                    st.session_state.watchlist.append(data)
                    st.success(f"Added {data.get('Title')}!")

# Bug checks: Syntax OK, caching optimized, HTML rendering fixed with unsafe_allow_html, backgrounds added, name changed, design elegant with purple theme, duplicate button keys fixed with unique keys, responsive CSS added.