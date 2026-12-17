import json
import os
import streamlit as st
import streamlit.components.v1 as components

from database import get_directions, get_place_by_name, get_places, get_predefined_list, init_db

# Page setup
st.set_page_config(
    page_title="CampusFind - VIT Bibwewadi",
    page_icon="📍",
    layout="wide"
)

# Make sure database is created on first run
init_db()


def build_map_html(places, route_path=None, selected_name=""):
    html_path = os.path.join(os.path.dirname(__file__), "campus_map.html")
    with open(html_path, "r", encoding="utf-8") as f:
        html_code = f.read()

    html_code = html_code.replace("__PLACES_JSON__", json.dumps(places))
    html_code = html_code.replace("__ROUTE_JSON__", json.dumps(route_path or []))
    html_code = html_code.replace("__SELECTED_JSON__", json.dumps(selected_name or ""))
    return html_code


# Header
st.title("CampusFind — VIT Bibwewadi Campus Navigation")
st.caption("Vishwakarma Institute of Technology, Survey No. 666, Upper Indira Nagar, Bibwewadi, Pune - 411037")

# Sidebar filters
st.sidebar.header("Search & Filter")
search_query = st.sidebar.text_input("Search room, lab, or place", placeholder="e.g. Library, 1204, Canteen")
categories = ["All", "Academic", "Lab", "Office", "Hall", "Facility", "Gate"]
selected_category = st.sidebar.selectbox("Category", categories)

filtered_places = get_places(category=selected_category, search_text=search_query)
all_places = get_places()
all_names = [p["name"] for p in all_places]

st.sidebar.markdown("---")
st.sidebar.write(f"Showing **{len(filtered_places)}** of **{len(all_places)}** campus places")

# Main tabs
tab1, tab2, tab3, tab4 = st.tabs(["Campus Map", "Directions", "Campus Directory", "About Project"])

# TAB 1: Interactive Map + Place Details
with tab1:
    col_map, col_info = st.columns([2.2, 1])

    with col_info:
        st.subheader("Location Details")
        if filtered_places:
            place_names = [p["name"] for p in filtered_places]
            chosen_name = st.selectbox("Select a place to view on map", place_names)
            place = get_place_by_name(chosen_name)

            if place:
                st.markdown(f"### {place['name']}")
                st.write(f"**Category:** {place['category']}")
                st.write(f"**Building:** {place['building']}")
                st.write(f"**Floor:** {place['floor']}")
                st.write(f"**Rooms / Code:** {place['rooms']}")
                st.write(f"**Timings:** {place['timings']}")
                st.info(place["info"])
        else:
            chosen_name = ""
            st.warning("No matching places found. Try clearing the search box.")

    with col_map:
        st.subheader("Interactive VIT Campus Map")
        map_html = build_map_html(filtered_places, selected_name=chosen_name)
        components.html(map_html, height=520)

# TAB 2: Predefined & Campus Directions
with tab2:
    st.subheader("Find Walking Directions Inside Campus")

    if "from_box" not in st.session_state:
        st.session_state.from_box = all_names[0]
    if "to_box" not in st.session_state:
        st.session_state.to_box = all_names[5] if len(all_names) > 5 else all_names[0]

    # Quick predefined route buttons
    st.write("**Popular Predefined Routes:**")
    presets = get_predefined_list()
    preset_cols = st.columns(4)
    for idx, pr in enumerate(presets[:4]):
        label = f"{pr['from_place'].split('(')[0].strip()} -> {pr['to_place'].split('(')[0].strip()}"
        if preset_cols[idx].button(label, key=f"preset_{idx}"):
            st.session_state.from_box = pr["from_place"]
            st.session_state.to_box = pr["to_place"]
            st.rerun()

    c1, c2 = st.columns(2)
    with c1:
        from_place = st.selectbox("From (Start Point)", all_names, key="from_box")
    with c2:
        to_place = st.selectbox("To (Destination)", all_names, key="to_box")

    route = get_directions(from_place, to_place)

    if route:
        m1, m2, m3 = st.columns(3)
        m1.metric("Distance", f"{route['distance_m']} m")
        m2.metric("Walk Time", f"{route['walk_time']} min")
        m3.metric("Route Type", "Predefined" if route["is_predefined"] else "General Path")

        col_steps, col_rmap = st.columns([1, 1.8])
        with col_steps:
            st.write("**Step-by-Step Directions:**")
            for i, step in enumerate(route["steps"], start=1):
                st.write(f"**{i}.** {step}")

        with col_rmap:
            route_map_html = build_map_html(all_places, route_path=route["path"])
            components.html(route_map_html, height=450)

# TAB 3: Full Table Directory
with tab3:
    st.subheader("All Campus Facilities & Rooms")
    table_data = []
    for p in filtered_places:
        table_data.append({
            "Place Name": p["name"],
            "Category": p["category"],
            "Building": p["building"],
            "Floor": p["floor"],
            "Rooms": p["rooms"],
            "Timings": p["timings"],
        })
    st.dataframe(table_data, use_container_width=True, hide_index=True)

# TAB 4: Project Info (useful for college demo / presentation)
with tab4:
    st.subheader("About CampusFind")
    st.write(
        """
        **CampusFind** is a First-Year Engineering project developed for **VIT Bibwewadi Campus, Pune**
        to help new students, parents, and visitors easily locate classrooms, labs, offices, seminar halls,
        and student facilities.
        """
    )
    st.write("**Technologies Used:**")
    st.markdown(
        """
        - **Python & Streamlit** for the web interface and server hosting
        - **HTML, CSS & JavaScript (Leaflet.js + OpenStreetMap)** for the interactive campus map
        - **SQLite (`campus.db`)** for storing campus locations and predefined routes
        """
    )
    st.write("**Future Scope:**")
    st.markdown(
        """
        - Indoor floor-by-floor navigation inside buildings
        - QR code boards at gates and buildings to open directions directly
        - Voice-guided directions and regional language support
        """
    )
