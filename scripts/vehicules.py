#!/usr/bin/env python3
"""Rentabilité énergétique des véhicules (energie-vehicules.html), depuis donnees/vehicules.json et le référentiel.

Un véhicule fait des allers-retours : plein à l'aller, vide au retour. Une seule unité pour tous : le MJ, de carburant
brûlé ou d'électricité (dans le jeu, 1 MJ de carburant brûlé dans un générateur donne 1 MJ d'électricité). Par mode :
- cap : charge d'un trajet (piles, ou m³) ; T : durée d'un aller-retour, quais compris (s) ;
- var : MJ dépensés par aller-retour ; veh : MW dépensés en permanence par véhicule (locomotive à l'arrêt, paire de
  ports d'un drone) ; fixe : MW permanents d'une paire de gares ; quai : occupation d'une gare par trajet (s).
Pour un débit demandé, véhicules et paires de gares sont arrondis à l'entier supérieur.

Usage : python3 scripts/vehicules.py            → tableaux récapitulatifs, sans rien écrire
        python3 scripts/vehicules.py --tester   → vérifie le modèle sur des valeurs calculées à la main ou mesurées
L'écriture dans la page passe par scripts/payloads.py.
"""
import json, math, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
V = json.loads((ROOT / "donnees" / "vehicules.json").read_text(encoding="utf-8"))
REF = json.loads((ROOT / "donnees" / "donnees-jeu.json").read_text(encoding="utf-8"))
DISTANCES = [1000, 2000, 5000]   # m, un aller
DEBITS = [1, 10, 50]             # piles/min demandées
D_REF = 2000                     # distance des tableaux par débit et par carburant
TRAINS = [1, 4, 8]               # wagons derrière une locomotive


def routier(v, d):
    s = V["stationRoutiere"]
    route = 2 * d / (v["kmh"] / 3.6)
    return {"cap": v.get("cases") or v["m3"], "T": route + 2 * s["quai"],
            "var": route * v["mw"] + 2 * s["quai"] * s["mw"], "veh": 0, "fixe": 0, "quai": s["quai"]}


def trajet_train(n, plein, d):
    """Un trajet de gare à gare sur voie plate : (durée, secondes à pleine puissance, MJ au-dessus du minimum)."""
    t = V["train"]
    v, v1, v2 = t["kmh"] / 3.6, t["kmhForce"] / 3.6, t["kmhFrein"] / 3.6
    m = t["masseLoco"] + n * (t["masseCharge"] if plein else t["masseWagon"])   # tonnes ; kN / t = m/s²
    # accélération : force constante jusqu'à kmhForce, puis puissance constante (force × vitesse)
    a, p = t["force"] / m, t["force"] * v1
    ta1, ta2 = v1 / a, m * (v * v - v1 * v1) / 2 / p
    da = v1 * v1 / 2 / a + m * (v ** 3 - v1 ** 3) / 3 / p
    # freinage : moteur (moins fort au-dessus de kmhFrein) et air
    air = t["airLoco"] + n * t["airWagon"]
    b1, b2 = (t["freinHaut"] + air) / m, (t["freinBas"] + air) / m
    tf = (v - v2) / b1 + v2 / b2
    df = (v * v - v2 * v2) / 2 / b1 + v2 * v2 / 2 / b2
    if da + df > d:
        raise SystemExit(f"vehicules.py : {d} m, trop court pour atteindre {t['kmh']} km/h avec {n} wagons")
    croisiere = (d - da - df) / v
    # puissance au-dessus du minimum : proportionnelle à l'effort (part de la force disponible à cette vitesse)
    effort = (t["resLoco"] + n * t["resWagon"][1 if plein else 0]) / (p / v)
    sup = t["mwMax"] - t["mwMin"]
    return ta1 + ta2 + croisiere + tf, ta1 + ta2, sup * (ta1 + ta2 + croisiere * effort)


def train(n, d, fluide=False, plafond=False):
    """plafond : majorant, locomotive à pleine puissance pendant tout le trajet."""
    t = V["train"]
    (t1, _, e1), (t2, _, e2) = trajet_train(n, True, d), trajet_train(n, False, d)
    if plafond:
        e1, e2 = ((t["mwMax"] - t["mwMin"]) * x for x in (t1, t2))
    return {"cap": n * t["m3" if fluide else "cases"], "T": t1 + t2 + 2 * t["quai"],
            "var": e1 + e2 + 2 * n * t["mwQuai"] * t["quai"],
            "veh": t["mwMin"], "fixe": 2 * t["mwGare"], "quai": t["quai"]}


def drone(d, carburant=None):
    x = V["drone"]
    return {"cap": x["cases"], "T": 2 * x["escale"] + 2 * d / x["ms"][carburant or x["reference"]],
            "var": x["mjTrajet"] + x["mjMetre"] * d, "veh": 2 * x["mwPort"], "fixe": 0, "quai": 0}


def par_unite(m):
    """MJ par pile (ou m³) avec un seul véhicule qui tourne sans attendre."""
    return (m["var"] + m["T"] * (m["veh"] + m["fixe"])) / m["cap"]


def debit_max(m):
    return m["cap"] * 60 / m["T"]


def pour_debit(m, q):
    """MW moyens et nombre de véhicules pour transporter q piles (ou m³) par minute."""
    n = math.ceil(q / debit_max(m) - 1e-9)
    gares = max(1, math.ceil(n * m["quai"] / m["T"] - 1e-9))
    return q / m["cap"] * m["var"] / 60 + n * m["veh"] + gares * m["fixe"], n


def modes(fluide=False):
    """(identité, fonction distance → modèle), pour les solides ou les fluides."""
    l = []
    for k, v in V["routiers"].items():
        if not k.startswith("_") and ("m3" in v) == fluide:
            l.append(({"id": k, "nom": v["nom"], "slug": v["slug"], "palier": v["palier"], "rec": v["rec"],
                       "kmh": v["kmh"], "mw": v["mw"]}, lambda d, v=v: routier(v, d)))
    t = V["train"]
    for n in TRAINS:
        s = "s" if n > 1 else ""
        l.append(({"id": f"train{n}", "nom": {"fr": f"Train, {n} wagon{s}", "en": f"Train, {n} car{s}"}, "slug": t["slug"],
                   "palier": t["palier"], "rec": t["rec"] + [t["recQuaiFluide" if fluide else "recQuai"]], "kmh": t["kmh"],
                   "wagons": n}, lambda d, n=n: train(n, d, fluide)))
    if not fluide:
        x = V["drone"]
        l.append(({"id": "drone", "nom": x["nom"], "slug": x["slug"], "palier": x["palier"], "rec": x["rec"],
                   "kmh": round(x["ms"][x["reference"]] * 3.6)}, drone))
    return l


def tableau(fluide=False):
    out = []
    for ident, f in modes(fluide):
        r = dict(ident, cap=f(D_REF)["cap"], dist=[[round(par_unite(f(d)), 4), round(debit_max(f(d)), 3)] for d in DISTANCES])
        if not fluide:
            r["debit"] = [[round(mw, 2), n] for mw, n in (pour_debit(f(D_REF), q) for q in DEBITS)]
        if "wagons" in ident:
            r["haut"] = [round(par_unite(train(ident["wagons"], d, fluide, True)), 4) for d in DISTANCES]
        out.append(r)
    return out


def carburants():
    """Drone à D_REF selon le carburant : unités par aller-retour, durée, débit, MJ par pile."""
    out = []
    for c, ms in V["drone"]["ms"].items():
        m = drone(D_REF, c)
        p = [r["palier"] for r in REF["recettes"].values() if r["palier"] is not None and any(i == c for i, _ in r["produits"])]
        out.append({"item": c, "ms": ms, "palier": max(min(p), V["drone"]["palier"]), "u": round(m["var"] / REF["items"][c]["energie"], 4),
                    "T": round(m["T"], 1), "debit": round(debit_max(m), 3), "mj": round(par_unite(m), 2)})
    return out


def tester():
    ko = []
    def verif(nom, v, attendu, tol=0.005):
        if abs(v - attendu) > abs(attendu) * tol:
            ko.append(nom)
        print(("ok   " if nom not in ko else "ÉCHEC"), f"{nom} : {v:.2f} (attendu {attendu})")
    # calcul à la main : 2 × 1 km à 89 km/h = 80,9 s à 75 MW, plus 16 s de quai à 20 MW, pour 48 piles
    c = routier(V["routiers"]["camion"], 1000)
    verif("camion, 1 km : MJ par pile", par_unite(c), (2000 / (89 / 3.6) * 75 + 320) / 48)
    verif("camion, 1 km : aller-retour (s)", c["T"], 96.9)
    # relevé de joueur (Steam, 2025) : 5 997 m, 128 carburants conditionnés par trajet
    verif("drone, 5 997 m : carburant conditionné", drone(5997, "Packaged Fuel")["var"] / REF["items"]["Packaged Fuel"]["energie"], 128)
    # page Talk:Drone du wiki : 2 500 m = 9 batteries
    verif("drone, 2 500 m : batteries", drone(2500)["var"] / REF["items"]["Battery"]["energie"], 9)
    # train : l'intégrale pas à pas redonne la durée et la distance d'accélération de la formule fermée
    t, m, v, s, dt = V["train"], 700, 0.0, 0.0, 0.0005
    n = 0
    while v < t["kmh"] / 3.6:
        v += min(t["force"], t["force"] * t["kmhForce"] / 3.6 / max(v, 1e-9)) / m * dt
        n += 1
    verif("train de 4 wagons pleins : accélération (s)", trajet_train(4, True, 2000)[1], round(n * dt, 2))
    a, b = train(4, 2000), train(4, 2000, plafond=True)
    if not par_unite(a) < par_unite(b):
        ko.append("majorant du train")
    # débit : au débit maximal d'un véhicule, les deux calculs se rejoignent ; juste au-dessus, il en faut deux
    for ident, f in modes() + modes(True):
        x = f(D_REF); q = debit_max(x); mw, k = pour_debit(x, q)
        if k != 1 or abs(mw * 60 / q - par_unite(x)) > 1e-6 or pour_debit(x, q * 1.01)[1] != 2:
            ko.append("débit " + ident["id"])
    print("véhicules : " + ("ÉCHEC : " + ", ".join(ko) if ko else "tous les tests passent"))
    return 1 if ko else 0


if __name__ == "__main__":
    if "--tester" in sys.argv:
        raise SystemExit(tester())
    for fl, u in ((False, "pile"), (True, "m³")):
        print(f"MJ par {u} (débit max /min) à " + ", ".join(f"{d / 1000:g} km" for d in DISTANCES))
        for r in tableau(fl):
            print(f"  {r['nom']['fr']:18}" + "".join(f"{mj:10.2f} ({q:7.1f})" for mj, q in r["dist"])
                  + (f"   majorant {r['haut']}" if "haut" in r else "")
                  + ("   MW (véhicules) : " + " · ".join(f"{mw:.0f} ({n})" for mw, n in r["debit"]) if "debit" in r else ""))
    for c in carburants():
        print(f"  {c['item']:24} palier {c['palier']}  {c['u']:8.3f} par trajet  {c['T']:6.1f} s  {c['debit']:.2f} piles/min  {c['mj']:.0f} MJ/pile")
