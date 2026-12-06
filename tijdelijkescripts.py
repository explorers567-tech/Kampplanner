import db

con = db.verbind()

r = con.execute("""
SELECT *
FROM assignments
LIMIT 1
""").fetchone()

print(dict(r))

con.close()