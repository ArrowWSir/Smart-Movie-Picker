import pandas as pd
import streamlit as st
import pickle
import requests
import html
import base64
import os

# --- 1. PAGE CONFIGURATION ---
st.set_page_config(page_title="Smart Movie Picker", layout="wide")


# --- 2. HELPER: BACKGROUND IMAGE ---
def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()


def set_background(png_file):
    if not os.path.exists(png_file):
        return """
        <style>
            .stApp { background: linear-gradient(135deg, #0e0e0e 0%, #1a1a1a 100%); }
        </style>
        """

    bin_str = get_base64_of_bin_file(png_file)
    return '''
    <style>
    .stApp {
        background-image: linear-gradient(rgba(0, 0, 0, 0.7), rgba(0, 0, 0, 0.7)), url("data:image/png;base64,%s");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }
    </style>
    ''' % bin_str


# Apply Background
st.markdown(set_background('background.jpg'), unsafe_allow_html=True)

# --- 3. CSS STYLING ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Lato:wght@300;400;700&family=Playfair+Display:wght@700&display=swap');

    /* Global Text */
    .stApp { color: #e0e0e0; font-family: 'Lato', sans-serif; }

    /* Title */
    h1 {
        font-family: 'Playfair Display', serif;
        color: #87CEEB;
        text-align: center;
        margin-bottom: 30px;
        text-shadow: 0 0 15px rgba(135, 206, 235, 0.6);
        font-size: 3.5rem;
    }

    /* --- FLIP CARD --- */
    .flip-card {
        background-color: transparent;
        width: 100%;
        max-width: 280px; 
        height: 440px;
        perspective: 1000px;
        margin: 0 auto 20px auto;
    }

    .flip-card-inner {
        position: relative;
        width: 100%;
        height: 100%;
        text-align: center;
        transition: transform 0.8s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        transform-style: preserve-3d;
        border-radius: 15px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.5);
    }

    .flip-card:hover .flip-card-inner {
        transform: rotateY(180deg);
        box-shadow: 0 0 30px rgba(135, 206, 235, 0.6);
    }

    .flip-card-front, .flip-card-back {
        position: absolute;
        width: 100%;
        height: 100%;
        -webkit-backface-visibility: hidden;
        backface-visibility: hidden;
        border-radius: 15px;
        overflow: hidden;
    }

    .flip-card-front img {
        width: 100%;
        height: 100%;
        object-fit: cover;
    }

    .flip-card-back {
        background: rgba(20, 20, 20, 0.85);
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
        color: white;
        transform: rotateY(180deg);
        display: flex;
        flex-direction: column;
        justify-content: flex-start;
        align-items: center;
        padding: 15px 20px;
        border: 1px solid #87CEEB;
        box-sizing: border-box;
    }

    .card-title {
        font-family: 'Playfair Display', serif;
        font-size: 1.2rem;
        color: #87CEEB;
        margin-bottom: 10px;
        line-height: 1.1;
        font-weight: bold;
        border-bottom: 1px solid #87CEEB;
        padding-bottom: 5px;
        width: 100%;
        text-align: center;
    }

    .info-row { margin-bottom: 8px; width: 100%; text-align: left; }

    .card-label {
        font-size: 0.7rem;
        color: #aaa;
        text-transform: uppercase;
        letter-spacing: 1px;
        font-weight: bold;
        margin-bottom: 2px;
    }

    .card-text { font-size: 0.9rem; color: #fff; line-height: 1.2; }

    .card-overview {
        font-size: 0.8rem;
        color: #ccc;
        margin-top: 10px;
        line-height: 1.4;
        font-style: italic;
        text-align: justify;
        overflow: hidden;
        display: -webkit-box;
        -webkit-line-clamp: 5;
        -webkit-box-orient: vertical;
    }

    /* Button Styling */
    div.stButton > button {
        background-color: rgba(0,0,0,0.5);
        color: #87CEEB;
        border: 2px solid #87CEEB;
        padding: 10px 20px;
        font-size: 1rem;
        font-weight: bold;
        border-radius: 4px;
        transition: 0.3s;
        display: block;
        width: 100%; /* Force Full Width */
    }
    div.stButton > button:hover {
        background-color: #87CEEB;
        color: #000;
        transform: scale(1.05);
        box-shadow: 0 0 20px rgba(135, 206, 235, 0.7);
    }
</style>
""", unsafe_allow_html=True)


# --- 4. DATA FUNCTIONS ---

def fetch_details(movie_id):
    try:
        api_key = 'aa759544fb9fe8a572afcc3111591c69'

        cred_resp = requests.get(f'https://api.themoviedb.org/3/movie/{movie_id}/credits?api_key={api_key}')
        cred_data = cred_resp.json() if cred_resp.status_code == 200 else {}

        movie_resp = requests.get(f'https://api.themoviedb.org/3/movie/{movie_id}?api_key={api_key}')
        movie_data = movie_resp.json() if movie_resp.status_code == 200 else {}

        director = next((c['name'] for c in cred_data.get('crew', []) if c['job'] == 'Director'), "Unknown")

        cast_list = [a['name'] for a in cred_data.get('cast', [])[:3]]
        cast = ", ".join(cast_list) if cast_list else "Unknown"

        genres_list = [g['name'] for g in movie_data.get('genres', [])[:3]]
        genres = ", ".join(genres_list) if genres_list else "Unknown"

        overview = movie_data.get('overview', 'No overview available.')
        poster_path = movie_data.get('poster_path')
        poster = f"https://image.tmdb.org/t/p/w500{poster_path}" if poster_path else "https://via.placeholder.com/500x750?text=No+Poster"

        return director, cast, genres, overview, poster
    except:
        return "Error", "Error", "Error", "Unavailable", "https://via.placeholder.com/500x750?text=Error"


def recommend(movie_name):
    try:
        idx = movies[movies['title'] == movie_name].index[0]
        distances = similarity[idx]
        movie_indices = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]

        recs = []
        for i in movie_indices:
            movie_id = movies.iloc[i[0]].movie_id
            title = movies.iloc[i[0]].title
            director, cast, genres, overview, poster = fetch_details(movie_id)

            recs.append({
                "title": html.escape(str(title)),
                "poster": poster,
                "director": html.escape(str(director)),
                "cast": html.escape(str(cast)),
                "genres": html.escape(str(genres)),
                "overview": html.escape(str(overview))
            })
        return recs
    except Exception as e:
        st.error(f"Error: {e}")
        return []


# --- 5. APP LOGIC ---

try:
    movies_dict = pickle.load(open('movie_dict.pkl', 'rb'))
    movies = pd.DataFrame(movies_dict)
    similarity = pickle.load(open('similarity.pkl', 'rb'))
except FileNotFoundError:
    st.error("Pickle files not found.")
    st.stop()

st.title('Smart Movie Picker')

# --- LAYOUT: SEARCH BAR & FULL WIDTH BUTTON ---
c1, c2, c3 = st.columns([1, 2, 1])

with c2:
    selected_movie_name = st.selectbox('Select a movie you like:', movies['title'].values)

    st.write("")  # Spacer

    # Button is now directly in 'c2', so it fills the full width of the column
    # matching the search bar perfectly.
    button_pressed = st.button('Recommend')

if button_pressed:
    with st.spinner('Curating recommendations...'):
        recommendations = recommend(selected_movie_name)

    if recommendations:
        st.write("")  # Spacer
        cols = st.columns(5)

        for i, mov in enumerate(recommendations):
            with cols[i]:
                card_html = f"""
<div class="flip-card">
  <div class="flip-card-inner">
    <div class="flip-card-front">
      <img src="{mov['poster']}" alt="{mov['title']}">
    </div>
    <div class="flip-card-back">
      <div class="card-title">{mov['title']}</div>
      <div class="info-row">
        <div class="card-label">Director</div>
        <div class="card-text">{mov['director']}</div>
      </div>
      <div class="info-row">
        <div class="card-label">Main Cast</div>
        <div class="card-text">{mov['cast']}</div>
      </div>
      <div class="info-row">
        <div class="card-label">Genres</div>
        <div class="card-text">{mov['genres']}</div>
      </div>
      <div class="card-overview">"{mov['overview']}"</div>
    </div>
  </div>
</div>
"""
                st.markdown(card_html, unsafe_allow_html=True)