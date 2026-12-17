import sqlite3
import json
import math
import os

DB_NAME = os.path.join(os.path.dirname(__file__), "campus.db")

# VIT Bibwewadi campus places collected for the navigation project
CAMPUS_PLACES = [
    ("Main Gate", "Gate", "Campus Entrance", "Ground", "Gate 1", 18.46306, 73.86736, "6:30 AM - 9:30 PM",
     "Main entry gate on Upper Indira Nagar Road. Visitor pass and security cabin are right here."),
    ("Building 1 (Main Building)", "Academic", "Building 1", "Ground - 3rd Floor", "1101 - 1412", 18.46356, 73.86776, "8:00 AM - 6:30 PM",
     "Main building with Computer Engineering & IT classrooms, faculty cabins, and central reception."),
    ("Admin & Student Section", "Office", "Building 1", "Ground Floor", "1001 - 1015", 18.46348, 73.86770, "10:00 AM - 4:30 PM",
     "Principal office, admissions counter, bonafide certificates, ID card desk, and scholarship section."),
    ("Exam Cell", "Office", "Building 1", "1st Floor", "1118 - 1122", 18.46354, 73.86785, "10:00 AM - 5:00 PM",
     "Exam form submission, hall tickets, grade cards, and revaluation queries."),
    ("CS & IT Computer Labs", "Lab", "Building 1", "2nd & 3rd Floor", "1204, 1208, 1305", 18.46364, 73.86783, "8:30 AM - 6:30 PM",
     "Programming, DBMS, Data Structures, and Cloud Computing practical labs."),
    ("Bajrangdas Lohiya Central Library", "Facility", "Library Block", "Ground - 2nd Floor", "LIB-G1 to 201", 18.46393, 73.86783, "8:00 AM - 8:00 PM",
     "Central library with textbooks, reference books, reading hall, and digital library computers."),
    ("Sharad Arena Auditorium", "Hall", "Cultural Wing", "Ground Floor", "AUD-SA", 18.46419, 73.86762, "During Events",
     "Air-conditioned auditorium (~600 seats) used for seminars, fests, and placement talks."),
    ("Seminar Hall Complex", "Hall", "West Annex", "1st Floor", "SH-101, SH-102", 18.46385, 73.86748, "8:30 AM - 6:00 PM",
     "Seminar halls for guest lectures, workshops, and department presentations."),
    ("Building 2 (E&TC & AI/DS)", "Academic", "Building 2", "Ground - 4th Floor", "2101 - 2415", 18.46398, 73.86829, "8:00 AM - 6:30 PM",
     "Houses Electronics & Telecommunication, Instrumentation, and AI & Data Science classrooms."),
    ("AI & ML Research Lab", "Lab", "Building 2", "3rd Floor", "2304, 2306", 18.46404, 73.86836, "9:00 AM - 6:00 PM",
     "Computer lab for Artificial Intelligence, Machine Learning, and project work."),
    ("E&TC VLSI & IoT Lab", "Lab", "Building 2", "1st Floor", "2108 - 2112", 18.46391, 73.86821, "8:30 AM - 6:00 PM",
     "Electronics lab with oscilloscopes, microcontroller kits, and IoT hardware."),
    ("Building 3 (DESH - First Year)", "Academic", "Building 3", "Ground - 3rd Floor", "3101 - 3314", 18.46362, 73.86856, "8:00 AM - 6:00 PM",
     "First Year Engineering (DESH) classrooms, Physics/Chemistry labs, and Chemical Engineering."),
    ("Building 4 (Mechanical & Civil)", "Academic", "Building 4", "Ground - 3rd Floor", "4101 - 4312", 18.46318, 73.86848, "8:00 AM - 6:00 PM",
     "Mechanical, Production, and Civil Engineering classrooms, CAD/CAM lab, and Central Workshop."),
    ("Training & Placement (T&P) Cell", "Office", "Central Annex", "Ground Floor", "TPO-01 - 06", 18.46338, 73.86794, "9:30 AM - 6:00 PM",
     "Placement office, interview cabins, and internship helpdesk."),
    ("Main Canteen & Fruit Corner", "Facility", "Food Plaza", "Ground Floor", "CAN-01, FC-02", 18.46326, 73.86815, "7:30 AM - 6:30 PM",
     "Student canteen for snacks, lunch, tea/coffee, and fresh fruit juices."),
    ("Boat Club Lawn & Sports Ground", "Facility", "Sports Area", "Open Ground", "SPT-01", 18.46421, 73.86868, "6:30 AM - 7:30 PM",
     "Outdoor ground for basketball, volleyball, college events, and student activities."),
    ("Student Parking & Stationery", "Facility", "West Perimeter", "Ground Level", "P1 / ST-01", 18.46318, 73.86755, "7:00 AM - 8:00 PM",
     "Two-wheeler parking near Main Gate and nearby Xerox/print shop for lab manuals."),
    ("Medical & First-Aid Room", "Facility", "Building 1 South", "Ground Floor", "MED-01", 18.46338, 73.86762, "8:30 AM - 6:30 PM",
     "First-aid medical assistance and rest room near Building 1."),
]

# Predefined walking directions between common campus locations
PREDEFINED_ROUTES = [
    (
        "Main Gate",
        "Building 1 (Main Building)",
        75,
        1,
        [
            "Enter from the Main Gate and walk straight past the security cabin.",
            "Continue along the paved pathway for ~50 meters.",
            "Turn slightly right to reach the main entrance porch of Building 1."
        ],
        [[18.46306, 73.86736], [18.46324, 73.86754], [18.46356, 73.86776]]
    ),
    (
        "Main Gate",
        "Admin & Student Section",
        65,
        1,
        [
            "Walk inside from Main Gate towards Building 1.",
            "Before the main stairs, take the ground-floor South Wing counter.",
            "You will see the Student Section and Admin Office boards."
        ],
        [[18.46306, 73.86736], [18.46328, 73.86756], [18.46348, 73.86770]]
    ),
    (
        "Main Gate",
        "Bajrangdas Lohiya Central Library",
        115,
        2,
        [
            "Enter through the Main Gate and walk north past the parking bay.",
            "Walk along the left side of Building 1 towards the Seminar Complex.",
            "Take the shaded lane on the right straight to the Central Library entrance."
        ],
        [[18.46306, 73.86736], [18.46356, 73.86756], [18.46385, 73.86756], [18.46393, 73.86783]]
    ),
    (
        "Main Gate",
        "Building 3 (DESH - First Year)",
        155,
        2,
        [
            "Walk straight from Main Gate towards Building 1 front lobby.",
            "Enter the Central Quadrangle (open lawn area in the middle).",
            "Walk straight across the quadrangle to reach Building 3 (First Year block)."
        ],
        [[18.46306, 73.86736], [18.46345, 73.86780], [18.46362, 73.86820], [18.46362, 73.86856]]
    ),
    (
        "Main Gate",
        "Sharad Arena Auditorium",
        140,
        2,
        [
            "From Main Gate, keep left along the West pathway past Building 1.",
            "Walk past the Seminar Hall Complex.",
            "Continue straight up the ramp to reach Sharad Arena Auditorium."
        ],
        [[18.46306, 73.86736], [18.46356, 73.86756], [18.46385, 73.86756], [18.46419, 73.86762]]
    ),
    (
        "Building 1 (Main Building)",
        "Main Canteen & Fruit Corner",
        60,
        1,
        [
            "Exit Building 1 from the main front lobby towards the Quadrangle.",
            "Turn right and walk south past the T&P Cell annex.",
            "Follow the walkway straight into the Main Canteen and Fruit Corner."
        ],
        [[18.46356, 73.86776], [18.46338, 73.86794], [18.46326, 73.86815]]
    ),
    (
        "Building 2 (E&TC & AI/DS)",
        "Training & Placement (T&P) Cell",
        85,
        1,
        [
            "Step out of Building 2 facing the Central Quadrangle.",
            "Walk diagonally southwest across the Quadrangle lawn.",
            "T&P Cell is right next to the south corner of Building 1."
        ],
        [[18.46398, 73.86829], [18.46365, 73.86810], [18.46338, 73.86794]]
    ),
    (
        "Building 3 (DESH - First Year)",
        "Building 4 (Mechanical & Civil)",
        55,
        1,
        [
            "Exit Building 3 front entrance.",
            "Turn left (south) along the eastern academic pathway.",
            "Building 4 and the Mechanical Workshop are straight ahead."
        ],
        [[18.46362, 73.86856], [18.46340, 73.86852], [18.46318, 73.86848]]
    ),
]


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS places (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            category TEXT NOT NULL,
            building TEXT NOT NULL,
            floor TEXT NOT NULL,
            rooms TEXT NOT NULL,
            lat REAL NOT NULL,
            lng REAL NOT NULL,
            timings TEXT NOT NULL,
            info TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS predefined_routes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_place TEXT NOT NULL,
            to_place TEXT NOT NULL,
            distance_m INTEGER NOT NULL,
            walk_time INTEGER NOT NULL,
            steps_json TEXT NOT NULL,
            path_json TEXT NOT NULL
        )
    """)

    # Insert data only if empty so it does not duplicate on rerun
    cur.execute("SELECT COUNT(*) FROM places")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            """
            INSERT INTO places (name, category, building, floor, rooms, lat, lng, timings, info)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            CAMPUS_PLACES
        )

    cur.execute("SELECT COUNT(*) FROM predefined_routes")
    if cur.fetchone()[0] == 0:
        for from_p, to_p, dist, mins, steps, path in PREDEFINED_ROUTES:
            cur.execute(
                """
                INSERT INTO predefined_routes (from_place, to_place, distance_m, walk_time, steps_json, path_json)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (from_p, to_p, dist, mins, json.dumps(steps), json.dumps(path))
            )

    conn.commit()
    conn.close()


def get_places(category="All", search_text=""):
    init_db()
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    rows = cur.execute("SELECT * FROM places ORDER BY id").fetchall()
    conn.close()

    results = []
    q = search_text.strip().lower()
    for r in rows:
        place = dict(r)
        if category != "All" and place["category"] != category:
            continue
        if q:
            text = f"{place['name']} {place['building']} {place['rooms']} {place['info']}".lower()
            if q not in text:
                continue
        results.append(place)
    return results


def get_place_by_name(name):
    init_db()
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM places WHERE name = ?", (name,)).fetchone()
    conn.close()
    return dict(row) if row else None


def calc_distance(lat1, lon1, lat2, lon2):
    # Basic Haversine formula to get approximate walking distance in meters
    r = 6371000
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)))


def get_directions(from_name, to_name):
    init_db()
    start = get_place_by_name(from_name)
    end = get_place_by_name(to_name)
    if not start or not end:
        return None

    if from_name == to_name:
        return {
            "distance_m": 0,
            "walk_time": 0,
            "steps": [f"You are already at {to_name} ({end['floor']})."],
            "path": [[start["lat"], start["lng"]]],
            "is_predefined": True,
        }

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    row = conn.execute(
        "SELECT * FROM predefined_routes WHERE from_place = ? AND to_place = ?",
        (from_name, to_name)
    ).fetchone()

    # Check if reverse route exists in database
    rev_row = None
    if not row:
        rev_row = conn.execute(
            "SELECT * FROM predefined_routes WHERE from_place = ? AND to_place = ?",
            (to_name, from_name)
        ).fetchone()
    conn.close()

    if row:
        return {
            "distance_m": row["distance_m"],
            "walk_time": row["walk_time"],
            "steps": json.loads(row["steps_json"]),
            "path": json.loads(row["path_json"]),
            "is_predefined": True,
        }

    if rev_row:
        rev_path = list(reversed(json.loads(rev_row["path_json"])))
        return {
            "distance_m": rev_row["distance_m"],
            "walk_time": rev_row["walk_time"],
            "steps": [
                f"Start from {from_name} ({start['building']}).",
                "Walk back along the campus pathway towards the Central Quadrangle.",
                f"Follow signboards to reach {to_name} ({end['floor']}, {end['rooms']})."
            ],
            "path": rev_path,
            "is_predefined": True,
        }

    # General fallback direction via Central Quadrangle
    dist = calc_distance(start["lat"], start["lng"], end["lat"], end["lng"])
    walk_mins = max(1, round(dist / 70))
    quad_point = [18.46362, 73.86812]

    return {
        "distance_m": dist,
        "walk_time": walk_mins,
        "steps": [
            f"Start at {from_name} ({start['building']}).",
            "Walk towards the Central Quadrangle walkway in the center of the campus.",
            f"Head towards {end['building']} and follow room signs to {to_name} ({end['floor']}, {end['rooms']})."
        ],
        "path": [[start["lat"], start["lng"]], quad_point, [end["lat"], end["lng"]]],
        "is_predefined": False,
    }


def get_predefined_list():
    init_db()
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT from_place, to_place, distance_m, walk_time FROM predefined_routes").fetchall()
    conn.close()
    return [dict(r) for r in rows]
