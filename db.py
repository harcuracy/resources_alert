# db.py
import sqlite3
import os
from serpapi import GoogleSearch
from dotenv import load_dotenv

# ---------------------------
# 0. Load environment variables
# ---------------------------
load_dotenv()
serpapi_api_key = os.getenv("SERPAPI_KEY")

# ---------------------------
# 1. Connect to SQLite
# ---------------------------
conn = sqlite3.connect("ekiti_resources.db")
cursor = conn.cursor()

# Create table with UNIQUE constraint to prevent duplicates
cursor.execute("""
CREATE TABLE IF NOT EXISTS serp_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT,
    query TEXT,
    title TEXT,
    link TEXT,
    snippet TEXT,
    UNIQUE(category, query, title)
)
""")

# ---------------------------
# 1b. Create table to track sent resources
# ---------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS sent_resources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT,
    resource_title TEXT,
    resource_link TEXT,
    UNIQUE(student_name, resource_title)
)
""")
conn.commit()

# ---------------------------
# 2. Define resource queries
# ---------------------------
ekiti_resources_queries = {
    "Funding_Grants": [
        "Ekiti State grant for young entrepreneurs",
        "Ekiti Enterprise Challenge 2025",
        "Ekiti SPIU Innovation Grant",
        "Ekiti State MSME Empowerment Program",
        "Tony Elumelu Foundation grant Nigeria",
        "African Development Bank funding Ekiti",
        "Bank of Industry SME grants Nigeria",
        "SMEDAN grants for startups Ekiti"
    ],
    "Scholarships_Education": [
        "Ekiti State scholarship for university students",
        "Federal Government scholarship Nigeria",
        "MTN Foundation scholarship Ekiti",
        "Dangote Foundation scholarship Nigeria",
        "Chevening scholarship Nigeria",
        "Mastercard Foundation scholarship Nigeria",
        "DAAD scholarship Nigeria"
    ],
    "Jobs_Internships": [
        "Internship Ekiti 2025",
        "Graduate trainee Ekiti",
        "Part-time jobs for students Ekiti",
        "Remote work opportunities Nigeria",
        "Junior positions Ekiti"
    ],
    "Training_Skill_Development": [
        "TVET programs Ekiti State",
        "Ekiti MSME Empowerment Program training",
        "IDEAS Project Innovation training Ekiti",
        "Online certification courses for students Nigeria",
        "Entrepreneurship training Ekiti State"
    ],
    "Competitions_Innovation": [
        "Ekiti Enterprise Challenge 2025",
        "Innovation grant competitions Ekiti",
        "Youth entrepreneurship competitions Nigeria",
        "Startup pitch competitions Ekiti"
    ],
    "Social_Government_Services": [
        "Youth empowerment programs Ekiti State",
        "Social grants for students Ekiti",
        "Government mentorship programs Ekiti",
        "Incubators for startups Ekiti"
    ],
    "Loans_Startup_Support": [
        "Bank of Industry youth loans Ekiti",
        "FATE Foundation entrepreneurship support Nigeria",
        "Startup loans for students Ekiti",
        "Microfinance loans Ekiti State"
    ]
}

# ---------------------------
# 3. Fetch resources from SerpAPI and save
# ---------------------------
for category, queries in ekiti_resources_queries.items():
    for q in queries:
        params = {
            "engine": "google",
            "q": q,
            "location": "Nigeria",
            "google_domain": "google.com",
            "gl": "ng",
            "hl": "en",
            "api_key": serpapi_api_key
        }
        search = GoogleSearch(params)
        results = search.get_dict()

        organic_results = results.get("organic_results", [])
        print(f"Query: {q} -> Found {len(organic_results)} results")

        for res in organic_results:
            try:
                cursor.execute("""
                INSERT INTO serp_results (category, query, title, link, snippet)
                VALUES (?, ?, ?, ?, ?)
                """, (
                    category,
                    q,
                    res.get("title"),
                    res.get("link"),
                    res.get("snippet")
                ))
                conn.commit()
            except sqlite3.IntegrityError:
                # Duplicate entry, skip
                continue

# ---------------------------
# 4. Done
# ---------------------------
cursor.execute("SELECT category, COUNT(*) FROM serp_results GROUP BY category")
print(cursor.fetchall())

print("✅ SerpAPI results saved to database without duplicates!")
conn.close()
