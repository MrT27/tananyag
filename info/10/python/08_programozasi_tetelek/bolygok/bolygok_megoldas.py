# BOLYGÓK – MEGOLDÁSOK
# Feladatonként klasszikus és Pythonra jellemző változat.
# A két változat ugyanazt az eredményt írja ki.

bolygo_nevek = ["Merkúr", "Vénusz", "Föld", "Mars", "Jupiter", "Szaturnusz", "Uránusz", "Neptunusz"]
tavolsagok_naptol = [57.9, 108.2, 149.6, 227.9, 778.6, 1433.5, 2872.5, 4495.1]  # millió km
tipusok = ["kőzetbolygó", "kőzetbolygó", "kőzetbolygó", "kőzetbolygó", "gázbolygó", "gázbolygó", "gázbolygó", "gázbolygó"]
holdak_szamai = [0, 0, 1, 2, 79, 82, 27, 14]
keringesi_idok = [88, 225, 365, 687, 4333, 10759, 30685, 60190]  # földi nap
forgasi_idok = [1407.6, 5832.5, 24, 24.6, 9.9, 10.7, 17.2, 16.1]  # földi óra


# 1. KŐZETBOLYGÓK
# Számold meg, hány kőzetbolygó szerepel a megadott adatok között!
print("\n1. feladat – Klasszikus megoldás")
darab = 0
for tipus in tipusok:
    if tipus == "kőzetbolygó":
        darab += 1
print(f"A megadott listában {darab} kőzetbolygó szerepel.")

print("\n1. feladat – Python-megoldás")
darab = tipusok.count("kőzetbolygó")
print(f"A megadott listában {darab} kőzetbolygó szerepel.")


# 2. HOLDAK ÖSSZESEN
# Számold ki, összesen hány holdjuk van a felsorolt bolygóknak!
print("\n2. feladat – Klasszikus megoldás")
osszes_hold = 0
for holdszam in holdak_szamai:
    osszes_hold += holdszam
print(f"A felsorolt bolygóknak összesen {osszes_hold} holdjuk van a megadott adatok szerint.")

print("\n2. feladat – Python-megoldás")
osszes_hold = sum(holdak_szamai)
print(f"A felsorolt bolygóknak összesen {osszes_hold} holdjuk van a megadott adatok szerint.")


# 3. A LEGRÖVIDEBB NAP
# Keresd meg, melyik bolygó forgási ideje a legkisebb! Írd ki a bolygó nevét!
print("\n3. feladat – Klasszikus megoldás")
min_index = 0
for i in range(1, len(forgasi_idok)):
    if forgasi_idok[i] < forgasi_idok[min_index]:
        min_index = i
print(f"A legrövidebb nap a {bolygo_nevek[min_index]} bolygón van.")

print("\n3. feladat – Python-megoldás")
min_ertek = min(forgasi_idok)
min_index = forgasi_idok.index(min_ertek)
print(f"A legrövidebb nap a {bolygo_nevek[min_index]} bolygón van.")


# 4. A NAPTÓL LEGTÁVOLABBI BOLYGÓ
# Keresd meg, melyik bolygó van a legtávolabb a Naptól! Írd ki a bolygó nevét!
print("\n4. feladat – Klasszikus megoldás")
max_index = 0
for i in range(1, len(tavolsagok_naptol)):
    if tavolsagok_naptol[i] > tavolsagok_naptol[max_index]:
        max_index = i
print(f"A Naptól legtávolabbi bolygó a {bolygo_nevek[max_index]}.")

print("\n4. feladat – Python-megoldás")
max_ertek = max(tavolsagok_naptol)
max_index = tavolsagok_naptol.index(max_ertek)
print(f"A Naptól legtávolabbi bolygó a {bolygo_nevek[max_index]}.")


# 5. NÉVRÉSZLET KERESÉSE
# Írd ki külön sorokba azoknak a bolygóknak a nevét, amelyek nevében szerepel a „nusz” szövegrész!
print("\n5. feladat – Klasszikus megoldás")
print("A 'nusz' szövegrészt tartalmazó bolygók:")
for nev in bolygo_nevek:
    if "nusz" in nev:
        print(nev)

print("\n5. feladat – Python-megoldás")
talalatok = [nev for nev in bolygo_nevek if "nusz" in nev]
print("A 'nusz' szövegrészt tartalmazó bolygók:")
print("\n".join(talalatok))


# 6. A PLÚTÓ
# Döntsd el, szerepel-e a Plútó a bolygók listájában! Az eredményt egész mondatban írd ki!
print("\n6. feladat – Klasszikus megoldás")
i = 0
while i < len(bolygo_nevek) and bolygo_nevek[i] != "Plútó":
    i += 1

if i < len(bolygo_nevek):
    print("A Plútó szerepel a bolygók listájában.")
else:
    print("A Plútó nem szerepel a bolygók listájában.")

print("\n6. feladat – Python-megoldás")
if "Plútó" in bolygo_nevek:
    print("A Plútó szerepel a bolygók listájában.")
else:
    print("A Plútó nem szerepel a bolygók listájában.")


# 7. EGY ÉV A JUPITEREN
# Keresd meg a Jupitert a bolygók listájában! Írd ki, hány földi napig tart egy év a Jupiteren!
print("\n7. feladat – Klasszikus megoldás")
i = 0
while i < len(bolygo_nevek) and bolygo_nevek[i] != "Jupiter":
    i += 1

if i < len(bolygo_nevek):
    print(f"A Jupiteren egy év {keringesi_idok[i]} földi napig tart.")
else:
    print("A Jupiter nem szerepel a bolygók listájában.")

print("\n7. feladat – Python-megoldás")
if "Jupiter" in bolygo_nevek:
    i = bolygo_nevek.index("Jupiter")
    print(f"A Jupiteren egy év {keringesi_idok[i]} földi napig tart.")
else:
    print("A Jupiter nem szerepel a bolygók listájában.")
