import re
import sqlite3

con = sqlite3.connect("data/kampplanner.db")
con.execute("PRAGMA foreign_keys = ON")

con.executescript("""
CREATE TABLE IF NOT EXISTS organisatie_uploads (
    id INTEGER PRIMARY KEY,
    organisatie_id INTEGER NOT NULL,
    originele_naam TEXT NOT NULL,
    opslag_naam TEXT NOT NULL,
    geupload_op DATETIME DEFAULT CURRENT_TIMESTAMP
);
""")