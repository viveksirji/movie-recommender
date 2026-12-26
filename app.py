import os
import html
import pickle
import requests
import streamlit as st

st.set_page_config(page_title="Movie Recommender", page_icon="🎬", layout="wide")

TMDB_API_KEY = os.getenv("TMDB_API_KEY")
st.sidebar.write("TMDB key: ✅ loaded" if TMDB_API_KEY else "TMDB key: ❌ missing")

# ---------- Custom CSS ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Poppins', sans-serif; }

.stApp {
    background: linear-gradient(-45deg, #0f0c29, #302b63, #24243e, #1a1a40);
    background-size: 400% 400%;
    animation: gradientShift 15s ease infinite;
}
@keyframes gradientShift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

.hero { text-align: center; padding: 1.5rem 0 1rem 0; animation: fadeDown 1s ease-out; }
.hero h1 {
    font-size: 2.8rem; font-weight: 700;
    background: linear-gradient(90deg, #e50914, #ffd200, #e50914);
    background-size: 200% auto;
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    animation: shine 3s linear infinite;
}
.hero p { color: #c9c9e0; font-size: 1.05rem; }
@keyframes shine { to { background-position: 200% center; } }
@keyframes fadeDown {
    from { opacity: 0; transform: translateY(-20px); }
    to { opacity: 1; transform: translateY(0); }
}

/* Netflix-style row */
.row {
    display: flex;
    gap: 1rem;
    overflow-x: auto;
    padding: 1rem 0.5rem 1.5rem 0.5rem;
    scroll-behavior: smooth;
}
.row::-webkit-scrollbar { height: 6px; }
.row::-webkit-scrollbar-thumb { background: #e50914; border-radius: 4px; }

.card {
    position: relative;
    flex: 0 0 180px;
    border-radius: 10px;
    overflow: hidden;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.5);
    transition: transform 0.35s ease, box-shadow 0.35s ease;
    animation: slideIn 0.6s ease both;
    cursor: pointer;
}
.card img {
    width: 100%;
    height: 270px;
    object-fit: cover;
    display: block;
}
.card:hover {
    transform: scale(1.12);
    z-index: 2;
    box-shadow: 0 12px 30px rgba(229, 9, 20, 0.45);
}
.card-title {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    padding: 2.5rem 0.6rem 0.6rem 0.6rem;
    background: linear-gradient(transparent, rgba(0,0,0,0.95));
    color: #fff;
    font-weight: 600;
    font-size: 0.95rem;
    opacity: 0;
    transition: opacity 0.3s ease;
}
.card:hover .card-title { opacity: 1; }

.no-poster {
    height: 270px;
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 1rem;
    background: linear-gradient(135deg, #302b63, #e50914);
    color: #ffffff;
    font-weight: 700;
    font-size: 1rem;
}

@keyframes slideIn {
    from { opacity: 0; transform: translateX(40px); }
    to { opacity: 1; transform: translateX(0); }
}

.section-title {
    color: #ffffff;
    font-size: 1.4rem;
    font-weight: 600;
    margin-top: 1.5rem;
}
.section-title i { color: #ffd200; }

.footer {
    text-align: center; color: #a9a9c8; font-size: 0.9rem;
    margin-top: 3rem; padding: 1rem;
    border-top: 1px solid rgba(255,255,255,0.1);
}
.footer span { color: #ffd200; font-weight: 600; }

.stButton > button {
    width: 100%;
    background: linear-gradient(90deg, #e50914, #b20710);
    color: #ffffff; font-weight: 700;
    border: none; border-radius: 8px; padding: 0.7rem;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.stButton > button:hover {
    transform: scale(1.03);
    box-shadow: 0 6px 20px rgba(229, 9, 20, 0.5);
    color: #ffffff;
}
</style>
""", unsafe_allow_html=True)

# ---------- Data ----------
movies = pickle.load(open('models/movies.pkl', 'rb'))
similarity = pickle.load(open('models/similarity.pkl', 'rb'))

def recommend(title, n=10):
    idx = movies[movies['title'] == title].index[0]
    scores = sorted(
        list(enumerate(similarity[idx])),
        key=lambda x: x[1],
        reverse=True
    )[1:n+1]
    return [movies.iloc[i[0]] for i in scores]

@st.cache_data(show_spinner=False)
def fetch_poster(movie_id):
    if not TMDB_API_KEY:
        return None
    try:
        if TMDB_API_KEY.startswith("eyJ"):   # Read Access Token
            headers, params = {"Authorization": f"Bearer {TMDB_API_KEY}"}, {}
        else:                                 # v3 API key
            headers, params = {}, {"api_key": TMDB_API_KEY}
        res = requests.get(
            f"https://api.themoviedb.org/3/movie/{movie_id}",
            headers=headers, params=params, timeout=5
        )
        path = res.json().get("poster_path")
        return f"https://image.tmdb.org/t/p/w500{path}" if path else None
    except requests.RequestException:
        return None

# ---------- Header ----------
st.markdown("""
<div class="hero">
    <h1>🎬 Movie Recommender by Vivek Pandey</h1>
    <p>Pick a movie you love and discover what to watch next</p>
</div>
""", unsafe_allow_html=True)

selected_movie = st.selectbox('Choose a movie you like', movies['title'].values)

if st.button('▶ Recommend'):
    with st.spinner('Finding your next favorite movies...'):
        results = recommend(selected_movie)

    st.markdown(f"<div class='section-title'>Because you liked <i>{html.escape(selected_movie)}</i></div>",
                unsafe_allow_html=True)

    cards_html = "<div class='row'>"
    for i, row in enumerate(results):
        title = html.escape(row['title'])
        poster = fetch_poster(row['movie_id'])
        if poster:
            inner = f'<img src="{poster}" alt="{title}"><div class="card-title">{title}</div>'
        else:
            inner = f'<div class="no-poster">{title}</div>'
        cards_html += f'<div class="card" style="animation-delay:{i * 0.08}s">{inner}</div>'
    cards_html += "</div>"
    st.markdown(cards_html, unsafe_allow_html=True)

st.markdown("""
<div class="footer">Created with ❤️ by <span>Vivek Pandey</span></div>
""", unsafe_allow_html=True)

