try:
    db.migreer_5()
    db.migreer_6()
    db.migreer_7()
except Exception as fout:
    print("Migratie mislukt:", fout)