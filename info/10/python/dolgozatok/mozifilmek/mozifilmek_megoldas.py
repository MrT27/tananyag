# MOZIFILMEK – TANÁRI MEGOLDÁSOK
# Feladatonként klasszikus és Pythonra jellemző változat.
# A két változat ugyanazt az eredményt írja ki.

filmek = ["Vuk", "Titanic", "Toy Story", "Kincsem", "Jégvarázs", "Avatar", "Toy Story 4", "Hídember"]
mufajok = ["animációs", "dráma", "animációs", "kaland", "animációs", "sci-fi", "animációs", "dráma"]
hosszak = [79, 195, 81, 120, 102, 162, 100, 140]  # perc
nezok = [12, 25, 18, 9, 30, 27, 22, 7]  # ezer néző (kitalált adat)
ertekelesek = [4.6, 4.8, 4.5, 4.1, 4.4, 4.3, 4.2, 3.9]  # 5-ös skálán (kitalált adat)


# 1. ANIMÁCIÓS FILMEK (5 pont)
# Számold meg, hány animációs film szerepel a listában!
print("\n1. feladat – Klasszikus megoldás")
darab = 0
for mufaj in mufajok:
    if mufaj == "animációs":
        darab += 1
print(f"A listában {darab} animációs film szerepel.")

print("\n1. feladat – Python-megoldás")
darab = mufajok.count("animációs")
print(f"A listában {darab} animációs film szerepel.")


# 2. ÖSSZES NÉZŐ (5 pont)
# Számold ki, összesen hány ezer néző látta a filmeket!
print("\n2. feladat – Klasszikus megoldás")
osszes = 0
for nezo in nezok:
    osszes += nezo
print(f"A filmeket összesen {osszes} ezer néző látta.")

print("\n2. feladat – Python-megoldás")
osszes = sum(nezok)
print(f"A filmeket összesen {osszes} ezer néző látta.")


# 3. A LEGRÖVIDEBB FILM (6 pont)
# Keresd meg, melyik film a legrövidebb! Írd ki a film címét és a hosszát!
print("\n3. feladat – Klasszikus megoldás")
min_index = 0
for i in range(1, len(hosszak)):
    if hosszak[i] < hosszak[min_index]:
        min_index = i
print(f"A legrövidebb film a {filmek[min_index]}, {hosszak[min_index]} perces.")

print("\n3. feladat – Python-megoldás")
min_index = hosszak.index(min(hosszak))
print(f"A legrövidebb film a {filmek[min_index]}, {hosszak[min_index]} perces.")


# 4. A LEGJOBB ÉRTÉKELÉSŰ FILM (6 pont)
# Keresd meg, melyik filmnek a legjobb az értékelése! Írd ki a film címét és az értékelését!
print("\n4. feladat – Klasszikus megoldás")
max_index = 0
for i in range(1, len(ertekelesek)):
    if ertekelesek[i] > ertekelesek[max_index]:
        max_index = i
print(f"A legjobb értékelésű film a {filmek[max_index]}, értékelése {ertekelesek[max_index]}.")

print("\n4. feladat – Python-megoldás")
max_index = ertekelesek.index(max(ertekelesek))
print(f"A legjobb értékelésű film a {filmek[max_index]}, értékelése {ertekelesek[max_index]}.")


# 5. TOY STORY FILMEK (6 pont)
# Írd ki külön sorokba azoknak a filmeknek a címét, amelyek címében szerepel a „Toy Story” szövegrész!
print("\n5. feladat – Klasszikus megoldás")
print("A 'Toy Story' szövegrészt tartalmazó filmek:")
for cim in filmek:
    if "Toy Story" in cim:
        print(cim)

print("\n5. feladat – Python-megoldás")
talalatok = [cim for cim in filmek if "Toy Story" in cim]
print("A 'Toy Story' szövegrészt tartalmazó filmek:")
print("\n".join(talalatok))


# 6. SCI-FI (5 pont)
# Döntsd el, van-e sci-fi a filmek között! Az eredményt egész mondatban írd ki!
print("\n6. feladat – Klasszikus megoldás")
i = 0
while i < len(mufajok) and mufajok[i] != "sci-fi":
    i += 1

if i < len(mufajok):
    print("Van sci-fi a filmek között.")
else:
    print("Nincs sci-fi a filmek között.")

print("\n6. feladat – Python-megoldás")
if "sci-fi" in mufajok:
    print("Van sci-fi a filmek között.")
else:
    print("Nincs sci-fi a filmek között.")


# 7. A JÉGVARÁZS HOSSZA (7 pont)
# Keresd meg a Jégvarázst a filmek listájában! Írd ki a hosszát óra és perc alakban (például: 1 óra 42 perc)!
print("\n7. feladat – Klasszikus megoldás")
i = 0
while i < len(filmek) and filmek[i] != "Jégvarázs":
    i += 1

if i < len(filmek):
    ora = hosszak[i] // 60
    perc = hosszak[i] % 60
    print(f"A Jégvarázs {ora} óra {perc} perc hosszú.")
else:
    print("A Jégvarázs nem szerepel a filmek listájában.")

print("\n7. feladat – Python-megoldás")
if "Jégvarázs" in filmek:
    i = filmek.index("Jégvarázs")
    ora, perc = divmod(hosszak[i], 60)
    print(f"A Jégvarázs {ora} óra {perc} perc hosszú.")
else:
    print("A Jégvarázs nem szerepel a filmek listájában.")
