import json
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

# ================== DANE ==================

def wczytaj_dane():
    try:
        with open("data.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        # Podstawowa struktura jeśli plik nie istnieje
        return {"zawodnicy": [], "dyscypliny": [], "sezony": {"aktywny": 1, "zamkniete": []}, "wyniki": []}

def zapisz_dane(dane):
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(dane, f, indent=2, ensure_ascii=False)

dane = wczytaj_dane()

# ================== OKNO ==================

root = tk.Tk()
root.title("Panel zawodów")
root.geometry("900x600")

kontener = tk.Frame(root)
kontener.pack(fill="both", expand=True)

lewa = tk.Frame(kontener)
lewa.pack(side="left", fill="both", expand=True, padx=(10, 5))

separator = ttk.Separator(kontener, orient="vertical")
separator.pack(side="left", fill="y")

prawa = tk.Frame(kontener, bg="#f0f0f0", width=260)
prawa.pack(side="left", fill="y", padx=(5, 10))



# ================== FUNKCJE POMOCNICZE NAWIGACJI ==================

def focus_na_dyscypliny(event=None):
    """Przeskakuje do listy dyscyplin i zaznacza pierwszą wolną od góry."""
    if lista_dyscyplin.size() > 0:
        lista_dyscyplin.focus_set()
        lista_dyscyplin.selection_clear(0, tk.END)
        lista_dyscyplin.selection_set(0)
        lista_dyscyplin.activate(0)

# ================== AUTOCOMPLETE ZAWODNIK ==================

# ================== DODAJ DYSCYPLINĘ ==================

tk.Label(lewa, text="Dodaj dyscyplinę", font=("Arial", 11, "bold")).pack(pady=(10, 5))

ramka_dodaj_dyscypline = tk.Frame(lewa)
ramka_dodaj_dyscypline.pack(fill="x", padx=10)

dyscyplina_var = tk.StringVar()
wiecej_lepiej_var = tk.BooleanVar(value=True)



entry_dyscyplina = tk.Entry(ramka_dodaj_dyscypline, textvariable=dyscyplina_var)
entry_dyscyplina.grid(row=0, column=0, sticky="ew")

btn_dodaj_dyscypline = tk.Button(
    ramka_dodaj_dyscypline,
    text="➕",
    width=4,
    state="disabled"
)

btn_dodaj_dyscypline.grid(row=0, column=1, padx=5)

ramka_dodaj_dyscypline.columnconfigure(0, weight=1)

chk_wiecej_lepiej = tk.Checkbutton(
    lewa,
    text="Więcej = lepiej",
    variable=wiecej_lepiej_var
)
chk_wiecej_lepiej.pack(anchor="w", padx=12)


tk.Label(lewa, text="Dodaj wynik", font=("Arial", 11, "bold")).pack(pady=10)

ramka_zawodnik = tk.Frame(lewa)
ramka_zawodnik.pack(fill="x", padx=10)

tk.Label(ramka_zawodnik, text="Imię zawodnika").pack(anchor="w")

ramka_input = tk.Frame(ramka_zawodnik)
ramka_input.pack(fill="x")

zawodnik_var = tk.StringVar()

entry_zawodnik = tk.Entry(ramka_input, textvariable=zawodnik_var)
entry_zawodnik.grid(row=0, column=0, sticky="ew")

btn_dodaj_zawodnika = tk.Button(
    ramka_input,
    text="➕",
    width=4,
    state="disabled"
)
btn_dodaj_zawodnika.grid(row=0, column=1, padx=5)

ramka_input.columnconfigure(0, weight=1)

lista = tk.Listbox(ramka_zawodnik, height=5)
lista.pack(fill="x")
lista.pack_forget()

def aktualizuj_liste(*args):
    tekst = zawodnik_var.get().strip().lower()
    lista.delete(0, tk.END)

    if not tekst:
        lista.pack_forget()
        return

    pasujace = []
    for z in dane["zawodnicy"]:
        id_str = str(z["id"])
        imie_str = z["imie"].lower()
        if tekst == id_str or tekst in imie_str:
            pasujace.append(z)

    if not pasujace:
        lista.pack_forget()
        return

    for zawodnik in pasujace:
        skladnia = f"[{zawodnik['id']}] {zawodnik['imie']}"
        lista.insert(tk.END, skladnia)

    lista.pack(fill="x")

def wybierz_z_listy(event=None):
    if not lista.curselection():
        return
    
    pelny_tekst = lista.get(lista.curselection())
    try:
        imie = pelny_tekst.split("]")[1].strip()
    except IndexError:
        imie = pelny_tekst

    zawodnik_var.set(imie)
    lista.pack_forget()
    entry_wynik.focus_set()

def sprawdz_zawodnika(*args):
    imie = zawodnik_var.get().strip().lower()
    istnieje = any(z["imie"].lower() == imie for z in dane["zawodnicy"])
    btn_dodaj_zawodnika.config(
        state="normal" if imie and not istnieje else "disabled"
    )

def sprawdz_dyscypline(*args):
    nazwa = dyscyplina_var.get().strip().lower()
    istnieje = any(d["nazwa"].lower() == nazwa for d in dane["dyscypliny"])
    btn_dodaj_dyscypline.config(
        state="normal" if nazwa and not istnieje else "disabled"
    )

def dodaj_nowego_zawodnika():
    imie = zawodnik_var.get().strip()
    if not imie: return
    dane["zawodnicy"].append({
        "id": len(dane["zawodnicy"]) + 1,
        "imie": imie
        
    })
    zapisz_dane(dane)
    btn_dodaj_zawodnika.config(state="disabled")
    messagebox.showinfo("OK", f"Dodano zawodnika: {imie}")

def dodaj_dyscypline():
    nazwa = dyscyplina_var.get().strip()
    if not nazwa:
        return

    dane["dyscypliny"].append({
        "id": len(dane["dyscypliny"]) + 1,
        "nazwa": nazwa,
        "wiecej_lepiej": wiecej_lepiej_var.get()
    })

    zapisz_dane(dane)
    dyscyplina_var.set("")
    wiecej_lepiej_var.set(True)
    odswiez_liste_dyscyplin()
    messagebox.showinfo("OK", f"Dodano dyscyplinę: {nazwa}")

dyscyplina_var.trace_add("write", sprawdz_dyscypline)
btn_dodaj_dyscypline.config(command=dodaj_dyscypline)
entry_dyscyplina.bind("<Return>", lambda e: btn_dodaj_dyscypline.invoke())


btn_dodaj_zawodnika.config(command=dodaj_nowego_zawodnika)
lista.bind("<Return>", wybierz_z_listy)
lista.bind("<Double-Button-1>", wybierz_z_listy)
zawodnik_var.trace_add("write", aktualizuj_liste)
zawodnik_var.trace_add("write", sprawdz_zawodnika)

# ================== WYNIK ==================
tk.Label(lewa, text="Wynik").pack(anchor="w", padx=10)
entry_wynik = tk.Entry(lewa)
entry_wynik.pack(fill="x", padx=10)

def zapisz_wynik(event=None):
    wejscie_wynik = entry_wynik.get().strip()
    if not wejscie_wynik: return

    try:
        wynik = float(wejscie_wynik)
    except ValueError:
        messagebox.showwarning("Błąd", "Wpisz poprawną liczbę!")
        return

    imie_z_pola = zawodnik_var.get().strip()
    zawodnik = next((z for z in dane["zawodnicy"] if z["imie"].lower() == imie_z_pola.lower()), None)
    
    if not zawodnik:
        messagebox.showwarning("Błąd", "Wybierz poprawnego zawodnika!")
        return

    if not lista_dyscyplin.curselection():
        messagebox.showwarning("Błąd", "Wybierz dyscyplinę!")
        return
    
    indeks = lista_dyscyplin.curselection()[0]
    nazwa_dysc = lista_dyscyplin.get(indeks)
    dysc = next(d for d in dane["dyscypliny"] if d["nazwa"] == nazwa_dysc)

    aktualny_sezon = str(dane["sezony"]["aktywny"])
    
    # Blokada
    if any(w["zawodnik_id"] == zawodnik["id"] and w["dyscyplina_id"] == dysc["id"] and str(w["sezon"]) == aktualny_sezon for w in dane["wyniki"]):
        messagebox.showerror("Blokada", f"Zawodnik już startował w {nazwa_dysc}!")
        return

    dane["wyniki"].append({
        "zawodnik_id": zawodnik["id"],
        "dyscyplina_id": dysc["id"],
        "wynik": wynik,
        "data": date.today().isoformat(),
        "sezon": aktualny_sezon
    })

    zapisz_dane(dane)
    entry_wynik.delete(0, tk.END)
    
    # Powrót do zawodnika (zaznaczony)
    entry_zawodnik.focus_set()
    entry_zawodnik.selection_range(0, tk.END)
    odswiez_liste_dyscyplin()

# ================== DYSCYPLINA ==================
tk.Label(lewa, text="Dyscyplina").pack(anchor="w", padx=10, pady=(10, 0))

ramka_dyscyplina = tk.Frame(lewa)
ramka_dyscyplina.pack(fill="x", padx=10)

lista_dyscyplin = tk.Listbox(ramka_dyscyplina, height=5, exportselection=False)
lista_dyscyplin.pack(side="left", fill="x", expand=True)

scroll_dysc = tk.Scrollbar(ramka_dyscyplina, orient="vertical", command=lista_dyscyplin.yview)
scroll_dysc.pack(side="right", fill="y")
lista_dyscyplin.config(yscrollcommand=scroll_dysc.set)

def odswiez_liste_dyscyplin(*args):
    imie = zawodnik_var.get().strip()
    aktualny_sezon = str(dane["sezony"]["aktywny"])
    zawodnik = next((z for z in dane["zawodnicy"] if z["imie"].lower() == imie.lower()), None)
    
    zablokowane_id = []
    if zawodnik:
        zablokowane_id = [w["dyscyplina_id"] for w in dane["wyniki"] if w["zawodnik_id"] == zawodnik["id"] and str(w["sezon"]) == aktualny_sezon]

    dostepne = [d for d in dane["dyscypliny"] if d["id"] not in zablokowane_id]
    zablokowane = [d for d in dane["dyscypliny"] if d["id"] in zablokowane_id]

    lista_dyscyplin.delete(0, tk.END)
    for d in dostepne:
        lista_dyscyplin.insert(tk.END, d["nazwa"])
        lista_dyscyplin.itemconfig(tk.END, fg="black")
    for d in zablokowane:
        lista_dyscyplin.insert(tk.END, d["nazwa"])
        lista_dyscyplin.itemconfig(tk.END, fg="red")

zawodnik_var.trace_add("write", odswiez_liste_dyscyplin)

# ================== BINDOWANIE I LOGIKA PRZYCISKÓW ==================

# 1. Enter w polu zawodnika (jeśli nie wybrano z listy ręcznie)
entry_zawodnik.bind("<Return>", lambda e: entry_wynik.focus_set())

# 2. Enter w polu wynik -> skok do dyscyplin
entry_wynik.bind("<Return>", focus_na_dyscypliny)

# 3. Enter na liście dyscyplin -> Zapis
lista_dyscyplin.bind("<Return>", zapisz_wynik)

# Przycisk też działa
btn_zapisz = tk.Button(lewa, text="Zapisz wynik", command=zapisz_wynik)
btn_zapisz.pack(pady=15)

# Nawigacja strzałkami na liście podpowiedzi
def focus_lista(event=None):
    if lista.size() == 0: return
    lista.focus_set()
    lista.selection_clear(0, tk.END)
    lista.selection_set(0)
    return "break"

entry_zawodnik.bind("<Down>", focus_lista)
btn_dodaj_dyscypline.config(command=dodaj_dyscypline)
entry_dyscyplina.bind(
    "<Return>",
    lambda e: btn_dodaj_dyscypline.invoke()
)


# ================== RESZTA FUNKCJI ==================

def zamknij_sezon():
    aktualny = str(dane["sezony"]["aktywny"])

    if not messagebox.askyesno("Zamknąć sezon?", f"Czy na pewno zamknąć sezon {aktualny}?"):
        return

    # ====== policz ranking sezonu ======
    wyniki_sezonu = [
        w for w in dane["wyniki"]
        if str(w.get("sezon")) == aktualny
    ]

    punkty = {}

    # inicjalizacja
    for w in wyniki_sezonu:
        punkty.setdefault(w["zawodnik_id"], 0)

    # grupowanie (dyscyplina)
    grupy = {}
    for w in wyniki_sezonu:
        klucz = w["dyscyplina_id"]
        grupy.setdefault(klucz, []).append(w)

    # liczenie punktów
    for dysc_id, grupa in grupy.items():
        dysc = next(d for d in dane["dyscypliny"] if d["id"] == dysc_id)

        grupa.sort(
            key=lambda w: w["wynik"],
            reverse=dysc["wiecej_lepiej"]
        )

        liczba = len(grupa)
        poprzedni = None
        osoby_przed = 0

        for i, w in enumerate(grupa):
            if poprzedni is None:
                osoby_przed = 0
            elif w["wynik"] != poprzedni:
                osoby_przed = i

            pkt = liczba - osoby_przed
            punkty[w["zawodnik_id"]] += pkt
            poprzedni = w["wynik"]

    # ====== ranking sezonu ======
    ranking = sorted(
        punkty.items(),
        key=lambda x: x[1],
        reverse=True
    )

    # ====== przyznaj medale ======
    # miejsca = {}
    # poprzednie = None
    # miejsce = 0
    # licznik = 0

    # for zid, pkt in ranking:
    #     licznik += 1
    #     if pkt != poprzednie:
    #         miejsce = licznik
    #     miejsca[zid] = miejsce
    #     poprzednie = pkt

    # for z in dane["zawodnicy"]:
    #     zid = z["id"]
    #     if zid not in miejsca:
    #         continue

    #     if miejsca[zid] == 1:
    #         z["medale"]["zloto"] += 1
    #     elif miejsca[zid] == 2:
    #         z["medale"]["srebro"] += 1
    #     elif miejsca[zid] == 3:
    #         z["medale"]["braz"] += 1

    # ====== zamknij sezon ======
    dane["sezony"]["zamkniete"].append(int(aktualny))
    dane["sezony"]["aktywny"] += 1

    zapisz_dane(dane)

    messagebox.showinfo(
        "Sezon zamknięty",
        # f"Medale przyznane 🏅\nRozpoczęto sezon {dane['sezony']['aktywny']}"
    )

tk.Button(lewa, text="🔒 Zamknij sezon", bg="#cc4444", fg="white", font=("Arial", 10, "bold"), command=zamknij_sezon).pack(pady=10)

# ================== KALKULATOR MIN -> SEK ==================
tk.Label(prawa, text="Przelicznik minut na sekundy", font=("Arial", 11, "bold")).pack(pady=(15, 5))
ramka_kalkulator = tk.Frame(prawa)
ramka_kalkulator.pack(fill="x", padx=10)
czas_var = tk.StringVar()
entry_czas = tk.Entry(ramka_kalkulator, textvariable=czas_var)
entry_czas.grid(row=1, column=0, sticky="ew")
ramka_kalkulator.columnconfigure(0, weight=1)
wynik_var = tk.StringVar(value="0 sek")
tk.Label(prawa, textvariable=wynik_var, font=("Arial", 12, "bold")).pack(pady=5)

def przelicz_czas():
    tekst = czas_var.get().strip()
    try:
        if ":" in tekst:
            m, s = tekst.split(":")
            total = int(m) * 60 + int(s)
        elif "." in tekst:
            m, s = tekst.split(".")
            total = int(m) * 60 + int(s)
        else:
            total = int(float(tekst))
        wynik_var.set(f"{total} sek")
    except:
        wynik_var.set("Błędny format")

tk.Button(prawa, text="Przelicz", command=przelicz_czas).pack(pady=5)
entry_czas.bind("<Return>", lambda e: przelicz_czas())

# ================== RZUTY DO KOSZA ==================

tk.Label(
    prawa,
    text="🏀 Rzuty do kosza",
    font=("Arial", 12, "bold"),
    bg="#f0f0f0"
).pack(pady=10)

info_var = tk.StringVar(value="Rzut: 0 / 20")
pkt_var = tk.StringVar(value="Punkty: 0")

tk.Label(prawa, textvariable=info_var, bg="#f0f0f0").pack()
tk.Label(prawa, textvariable=pkt_var, font=("Arial", 11, "bold"), bg="#f0f0f0").pack(pady=5)

rzuty = {
    "nr": 0,
    "punkty": 0,
    "seria": 0
}

def reset_rzutow():
    rzuty["nr"] = 0
    rzuty["punkty"] = 0
    rzuty["seria"] = 0
    info_var.set("Rzut: 0 / 20")
    pkt_var.set("Punkty: 0")

def rzut(trafiony: bool):
    if rzuty["nr"] >= 20:
        return

    rzuty["nr"] += 1

    if trafiony:
        rzuty["seria"] += 1
        rzuty["punkty"] += rzuty["seria"]
    else:
        rzuty["seria"] = 0

    info_var.set(f"Rzut: {rzuty['nr']} / 20")
    pkt_var.set(f"Punkty: {rzuty['punkty']}")

    if rzuty["nr"] == 20:
        messagebox.showinfo(
            "Koniec serii",
            f"Koniec rzutów!\nPunkty: {rzuty['punkty']}"
        )

tk.Button(
    prawa,
    text="✅ Trafiony",
    width=15,
    bg="#55aa55",
    fg="white",
    command=lambda: rzut(True)
).pack(pady=5)

tk.Button(
    prawa,
    text="❌ Nietrafiony",
    width=15,
    bg="#cc4444",
    fg="white",
    command=lambda: rzut(False)
).pack(pady=5)

tk.Button(
    prawa,
    text="🔄 Reset",
    width=15,
    command=reset_rzutow
).pack(pady=10)

# ================== DART ==================

tk.Label(
    prawa,
    text="🎯 Dart – licznik punktów",
    font=("Arial", 12, "bold"),
    bg="#f0f0f0"
).pack(pady=10)

dart_info_var = tk.StringVar(value="Rzut: 0 / 12")
dart_pkt_var = tk.StringVar(value="Punkty: 0")
dart_bonus_var = tk.StringVar(value="Bonusowe rzuty: 0 / 8")

tk.Label(prawa, textvariable=dart_info_var, bg="#f0f0f0").pack()
tk.Label(prawa, textvariable=dart_pkt_var, font=("Arial", 11, "bold"), bg="#f0f0f0").pack()
tk.Label(prawa, textvariable=dart_bonus_var, bg="#f0f0f0").pack(pady=(0, 5))

# Pole do wpisywania punktów
dart_wynik_var = tk.StringVar()

entry_dart = tk.Entry(prawa, textvariable=dart_wynik_var, justify="center")
entry_dart.pack(pady=5)
entry_dart.focus_set()

dart = {
    "rzuty": 0,
    "limit": 12,
    "bonus": 0,
    "punkty": 0
}
def reset_dart():
    dart["rzuty"] = 0
    dart["limit"] = 12
    dart["bonus"] = 0
    dart["punkty"] = 0

    dart_info_var.set("Rzut: 0 / 12")
    dart_pkt_var.set("Punkty: 0")
    dart_bonus_var.set("Bonusowe rzuty: 0 / 8")
def rzut_dart(event=None):
    if dart["rzuty"] >= dart["limit"]:
        return

    tekst = dart_wynik_var.get().strip()

    try:
        punkty = int(tekst)
    except ValueError:
        messagebox.showwarning("Błąd", "Wpisz liczbę 0–60")
        return

    if punkty < 0 or punkty > 60:
        messagebox.showwarning("Błąd", "Wynik musi być od 0 do 60")
        return

    dart["rzuty"] += 1
    dart["punkty"] += punkty

    # BONUS TYLKO ZA 60
    if punkty == 60 and dart["bonus"] < 8:
        dart["bonus"] += 1
        dart["limit"] = 12 + dart["bonus"]

    dart_info_var.set(f"Rzut: {dart['rzuty']} / {dart['limit']}")
    dart_pkt_var.set(f"Punkty: {dart['punkty']}")
    dart_bonus_var.set(f"Bonusowe rzuty: {dart['bonus']} / 8")

    dart_wynik_var.set("")
    entry_dart.focus_set()

    if dart["rzuty"] == dart["limit"]:
        messagebox.showinfo(
            "Koniec darta",
            f"Koniec rzutów!\nPunkty: {dart['punkty']}\nRzuty: {dart['limit']}"
        )

tk.Button(
    prawa,
    text="➕ Dodaj rzut",
    width=15,
    command=rzut_dart
).pack(pady=5)

entry_dart.bind("<Return>", rzut_dart)
def reset_dart():
    dart["rzuty"] = 0
    dart["limit"] = 12
    dart["bonus"] = 0
    dart["punkty"] = 0

    dart_info_var.set("Rzut: 0 / 12")
    dart_pkt_var.set("Punkty: 0")
    dart_bonus_var.set("Bonusowe rzuty: 0 / 8")
    dart_wynik_var.set("")
    entry_dart.focus_set()

tk.Button(
    prawa,
    text="🔄 Reset Darta",
    width=15,
    command=reset_dart
).pack(pady=10)




# Start programu
odswiez_liste_dyscyplin()
root.mainloop()