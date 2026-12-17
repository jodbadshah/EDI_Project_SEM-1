# CampusFind — College Navigation System (VIT Bibwewadi, Pune)

A web-based campus navigation system built for **Vishwakarma Institute of Technology (VIT), Bibwewadi Campus, Pune**. It helps students, parents, faculty, and visitors locate buildings, classrooms, labs, offices, seminar halls, and campus facilities using an interactive map and predefined walking directions.

## Project Files
- `app.py` — Main Streamlit web application
- `database.py` — SQLite database setup (`campus.db`), campus location data, and route lookup
- `campus_map.html` — Interactive map powered by HTML, CSS, JavaScript, and Leaflet.js (OpenStreetMap)
- `requirements.txt` — Python dependency (`streamlit`)

## How to Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## How to Host on Streamlit Community Cloud (Using GitHub)
1. Create a new repository on GitHub (for example, `CampusFind-VIT`).
2. Upload all files from this folder (`app.py`, `database.py`, `campus_map.html`, `requirements.txt`, `README.md`, `.gitignore`).
3. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
4. Click **Create app**, choose your repository and branch (`main`), and set **Main file path** to `app.py`.
5. Click **Deploy** — your website will go live with a public URL.
