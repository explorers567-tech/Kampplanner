import db

for r in db.haal_rollen():
    if r["code"] == "L":
        print(dict(r))