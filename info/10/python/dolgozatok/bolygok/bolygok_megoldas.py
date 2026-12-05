# Bolygók neve
bolygo_nevek = ["Merkúr", "Vénusz", "Föld", "Mars", "Jupiter", "Szaturnusz", "Uránusz", "Neptunusz"]

# Naptól mért távolság (millió km-ben)
tavolsagok_naptol = [57.9, 108.2, 149.6, 227.9, 778.6, 1433.5, 2872.5, 4495.1]

# Bolygók típusa
tipusok = ["kőzetbolygó", "kőzetbolygó", "kőzetbolygó", "kőzetbolygó", "gázbolygó", "gázbolygó", "gázbolygó", "gázbolygó"]

# Holdak száma
holdak_szamai = [0, 0, 1, 2, 79, 82, 27, 14]

# Keringési idő (egy év hossza Földi napokban)
keringesi_idok = [88, 225, 365, 687, 4333, 10759, 30685, 60190]

# Forgási idő (egy nap hossza Földi órákban)
forgasi_idok = [1407.6, 5832.5, 24, 24.6, 9.9, 10.7, 17.2, 16.1]


# 1. Számold meg hány kőzetbolygó van!
db = 0
for tipus in tipusok:
    if tipus == "kőzetbolygó":
        db += 1
print(f"{db} darab kőzetbolygó van a Naprendszerben.")


# 2. Számold össze hány hold van összesen a Naprendszerben?
osszes_hold = sum(holdak_szamai)
print(f"Összesen {osszes_hold} db hold van a Naprendszerben.")


# 3. Melyik bolygón a legrövidebb egy nap? (Melyik forgási ideje a legkisebb?)
min_ertek = forgasi_idok[0]
min_index = 0

for i in range(len(forgasi_idok)):
    if forgasi_idok[i] < min_ertek:
        min_ertek = forgasi_idok[i]
        min_index = i

print(f"{bolygo_nevek[min_index]} bolygón a legrövidebb egy nap. ")


# 4. Melyik bolygó van a legtávolabb a Naptól?
max_ertek = tavolsagok_naptol[0]
max_index = 0

for i in range(len(tavolsagok_naptol)):
    if tavolsagok_naptol[i] > max_ertek:
        max_ertek = tavolsagok_naptol[i]
        max_index = i

print(f"{bolygo_nevek[max_index]} bolygó van a legtávolabb a Naptól.")


# 5. Írasd ki azokat a bolygókat amiknek a neve tartalmazza a "nusz" karakterláncot!
for nev in bolygo_nevek:
    if "nusz" in nev:
        print(nev)


# 6. Benne van-e a Plútó a listában?
keresett_bolygo = "Plútó"
if keresett_bolygo in bolygo_nevek:
    print(f"A {keresett_bolygo} benne van a listában.")
else:
    print(f"A {keresett_bolygo} nincs benne a listában.")


# 7. A Jupiteren hány napig tart egy év?
i = 0
while bolygo_nevek[i] != "Jupiter":
    i += 1

# Eredmény kiírása
print(f"A Jupiteren egy év {keringesi_idok[i]} Földi napig tart.")
