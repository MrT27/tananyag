# 1. Adásjel
def adasjel():
    print("Adásban")


# 2. Kétszeri hívás
def ket_jelzes():
    adasjel()
    adasjel()


# 3. Műsorcím
def musorcim(cim):
    print(f"Műsor: {cim}")


# 4. Műsorcsík
def csik(jel, darab):
    print(jel * darab)


# 5. Sorszámozott ismétlés
def ismetles(cim, darab):
    for i in range(1, darab + 1):
        print(f"{i}. {cim}")


# 6. Percből másodperc
def perc_mp(perc):
    return perc * 60


# 7. Teljes hossz
def teljes_mp(perc, mp):
    return perc_mp(perc) + mp


# 8. Ismétlések ideje
def ismetelt_ido(hossz, darab):
    return hossz * darab


# 9. Rádiós blokk
def blokkido(hossz, darab, szunet):
    return ismetelt_ido(hossz, darab) + szunet


# 10. Print-hiba javítása
def jelzessel(hossz):
    return hossz + 5


# 11. Hosszúság ellenőrzése
def belefer(hossz, keret):
    return hossz <= keret


# 12. Cím egységesítése
def normalizalt_cim(cim):
    return cim.strip().lower()


# 13. Azonos címek
def azonos_cim(elso, masodik):
    a = normalizalt_cim(elso)
    b = normalizalt_cim(masodik)
    if not a or not b:
        return False
    return a == b


# 14. Státusz
def musor_statusz(hossz, keret):
    if belefer(hossz, keret):
        return "Belefér"
    return "Túl hosszú"


# 15. Maradék idő
def maradek_ido(keret, hossz):
    if hossz > keret:
        return 0
    return keret - hossz


# 16. Összidő
def osszes_ido(idok):
    osszeg = 0
    for ido in idok:
        osszeg += ido
    return osszeg


# 17. Megszámlálás
def rovidek_szama(idok, keret):
    darab = 0
    for ido in idok:
        if belefer(ido, keret):
            darab += 1
    return darab


# 18. Átlag
def atlag_ido(idok):
    if not idok:
        return None
    return sum(idok) / len(idok)


# 19. Kiválogatás
def rovidek(idok, keret):
    eredmeny = []
    for ido in idok:
        if belefer(ido, keret):
            eredmeny.append(ido)
    return eredmeny


# 20. Eldöntés
def van_tul_hosszu(idok, keret):
    for ido in idok:
        if not belefer(ido, keret):
            return True
    return False


# 21. Első találat
def elso_cimhely(cimek, cim):
    for i in range(len(cimek)):
        if cimek[i] == cim:
            return i
    return None


# 22. Műsor hossza
def cim_hossza(cimek, idok, cim):
    hely = elso_cimhely(cimek, cim)
    if hely is None:
        return None
    return idok[hely]


# 23. Keresés eltérő írásmóddal
def cimhely_egysegesen(cimek, cim):
    for i in range(len(cimek)):
        if azonos_cim(cimek[i], cim):
            return i
    return None


# 24. Minimum helye
def min_hely(idok):
    if not idok:
        return None
    hely = 0
    for i in range(1, len(idok)):
        if idok[i] < idok[hely]:
            hely = i
    return hely


# 25. A legrövidebb műsor
def legrovidebb_cim(cimek, idok):
    hely = min_hely(idok)
    if hely is None:
        return None
    return cimek[hely]


# 26. Idő kijelzése
def ido_szoveg(mp):
    perc = mp // 60
    maradek = mp % 60
    return f"{perc}:{maradek:02d}"


# 27. Keretállapot
def keret_szoveg(ido, keret):
    if belefer(ido, keret):
        return f"Marad: {ido_szoveg(keret - ido)}"
    return f"Túllépés: {ido_szoveg(ido - keret)}"


# 28. Műsorjelentés
def musorjelentes(cimek, idok, keret):
    if not idok:
        return "Nincs műsor."
    ido = osszes_ido(idok)
    cim = legrovidebb_cim(cimek, idok)
    return f"Összidő: {ido_szoveg(ido)}; legrövidebb: {cim}; {keret_szoveg(ido, keret)}"


# 29. Próbák a miniprojekthez
def jelentes_probak():
    assert musorjelentes([], [], 60) == "Nincs műsor."
    assert musorjelentes(["A", "B"], [30, 30], 60) == "Összidő: 1:00; legrövidebb: A; Marad: 0:00"
    assert musorjelentes(["A"], [61], 60) == "Összidő: 1:01; legrövidebb: A; Túllépés: 0:01"


# 30. Átvitel a Bolygók adataira
def legtobb_holdu_bolygo(nevek, holdak):
    if not holdak:
        return None
    hely = 0
    for i in range(1, len(holdak)):
        if holdak[i] > holdak[hely]:
            hely = i
    return nevek[hely]


if __name__ == "__main__":
    adasjel()
    print(musorjelentes(["Hírek", "Sport"], [85, 180], 300))
    jelentes_probak()
    print("A miniprojekt három ellenőrzése sikeres.")
