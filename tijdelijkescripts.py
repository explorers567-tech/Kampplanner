import db

con = db.verbind()

gevonden = False

for r in con.execute("""
    SELECT code, omschrijving
    FROM roles
    ORDER BY code
"""):
    if "pion" in r["omschrijving"].lower():
        print(dict(r))
        gevonden = True

if not gevonden:
    print("Geen pionierrol gevonden")

con.close()