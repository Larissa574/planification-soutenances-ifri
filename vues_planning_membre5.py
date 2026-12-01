"""
vues_planning_membre5.py  --  Lot L14 : vues de planning (remplace le visualiseur.html absent du zip).

Produit, pour une instance et une ou deux solutions (par ex. glouton puis recuit) :
  - une vue « enseignants » : une ligne par enseignant, une colonne par créneau des jours utilisés ;
    pré-soutenances, finales, créneaux d'attente (f2) et indisponibilités sont visibles d'un coup d'œil ;
    la charge de chaque enseignant (f3) est rappelée en bout de ligne ;
  - une vue « salles » des finales ;
  - un résumé texte (vecteur f1..f5 recalculé par validator.py, duos les plus utilisés, encadrants regroupés).

Usage :
    python vues_planning_membre5.py data/small_01.json glouton.json recuit.json --noms Glouton "Recuit simulé" \
        --sortie analyses_membre5/plannings/small_01
"""
import argparse
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle

RACINE = Path(__file__).resolve().parent
COUL = {
    "predefence": "#257de0",   # bleu
    "final": "#00b894",        # aqua
    "attente": "#f2a600",      # jaune : créneau d'attente entre deux séances du même jour (f2)
    "indispo": "#ececec",
    "libre": "#ffffff",
}
TEXTE, TEXTE2 = "#191919", "#666666"


def charger(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def metriques(instance_path, solution_path):
    """Recalcule les critères avec le validateur officiel (il fait foi) ; il écrit un rapport JSON sur stdout."""
    r = subprocess.run([sys.executable, str(RACINE / "validator.py"), str(instance_path), str(solution_path)],
                       capture_output=True, text=True, encoding="utf-8")
    try:
        return json.loads(r.stdout)
    except json.JSONDecodeError:
        return {"valid": r.returncode == 0, "metrics": {}, "brut": r.stdout[-500:]}


def jours_utilises(inst):
    return sorted(set(inst["predefence_days"]) | set(inst["final_defence_days"]))


def dispo(entite):
    return {(a["day"], s) for a in entite.get("availability", []) for s in a["slots"]}


def occupation_enseignants(inst, sol):
    """{enseignant: {(jour, creneau): phase}}"""
    sup = {s["id"]: s["supervisor_id"] for s in inst["students"]}
    occ = defaultdict(dict)
    for x in sol["sessions"]:
        membres = [x["president_id"], x["examiner_id"]]
        if x["phase"] == "final":
            membres.append(sup[x["student_id"]])
        for t in membres:
            occ[t][(x["day"], x["slot"])] = x["phase"]
    return occ


def dessiner_enseignants(ax, inst, sol, titre, metr):
    jours = jours_utilises(inst)
    S = inst["slots_per_day"]
    profs = [t["id"] for t in inst["teachers"]]
    dispos = {t["id"]: dispo(t) for t in inst["teachers"]}
    occ = occupation_enseignants(inst, sol)
    sep = 1  # colonne vide entre deux jours
    colonne = {}
    c = 0
    for d in jours:
        for s in range(S):
            colonne[(d, s)] = c
            c += 1
        c += sep
    ncol = c - sep
    for i, t in enumerate(profs):
        y = len(profs) - 1 - i
        for (d, s), x in colonne.items():
            if (d, s) in occ[t]:
                coul = COUL[occ[t][(d, s)]]
            elif (d, s) not in dispos[t]:
                coul = COUL["indispo"]
            else:
                coul = COUL["libre"]
            ax.add_patch(Rectangle((x, y), 1, 1, facecolor=coul, edgecolor="white", linewidth=0.4))
        # créneaux d'attente : entre la première et la dernière séance d'un même jour
        for d in jours:
            pris = sorted(s for (dd, s) in occ[t] if dd == d)
            if len(pris) >= 2:
                for s in range(pris[0] + 1, pris[-1]):
                    if (d, s) not in occ[t]:
                        x = colonne[(d, s)]
                        ax.add_patch(Rectangle((x, y), 1, 1, facecolor=COUL["attente"], edgecolor="white",
                                               linewidth=0.4))
        ax.text(ncol + 0.6, y + 0.5, str(len(occ[t])), va="center", fontsize=6.5, color=TEXTE2)
    # étiquettes
    for d in jours:
        x0 = colonne[(d, 0)]
        periode = "pré" if d in inst["predefence_days"] else "finale"
        ax.text(x0 + S / 2, len(profs) + 0.4, f"J{d}\n{periode}", ha="center", va="bottom", fontsize=6.5,
                color=TEXTE2)
    ax.text(ncol + 0.6, len(profs) + 0.4, "séances", ha="left", va="bottom", fontsize=6.5, color=TEXTE2)
    ax.set_yticks([len(profs) - 1 - i + 0.5 for i in range(len(profs))])
    ax.set_yticklabels(profs, fontsize=6 if len(profs) > 30 else 7, color=TEXTE2)
    ax.set_xticks([])
    ax.set_xlim(0, ncol + 3)
    ax.set_ylim(0, len(profs) + (3.2 if len(profs) <= 30 else 6))
    for cote in ax.spines.values():
        cote.set_visible(False)
    ax.tick_params(length=0)
    m = metr.get("metrics", {})
    vect = tuple(m.get(k) for k in ["teacher_presence_days", "teacher_idle_slots", "teacher_load_range",
                                    "supervisor_group_breaks", "distinct_jury_pairs"])
    ax.set_title(f"{titre}  —  (f1, f2, f3, f4, f5) = {vect}  —  valide : {'oui' if metr.get('valid') else 'NON'}",
                 fontsize=10, color=TEXTE, loc="left")


def legende(fig):
    elems = [Patch(facecolor=COUL["predefence"], label="pré-soutenance (en ligne)"),
             Patch(facecolor=COUL["final"], label="finale (en salle)"),
             Patch(facecolor=COUL["attente"], label="créneau d'attente (compte dans f2)"),
             Patch(facecolor=COUL["indispo"], label="enseignant indisponible"),
             Patch(facecolor="white", edgecolor="#cccccc", label="disponible, libre")]
    fig.legend(handles=elems, loc="lower center", ncol=5, frameon=False, fontsize=8)


def vue_enseignants(inst, sols, noms, metrs, sortie):
    n = len(sols)
    nprof = len(inst["teachers"])
    ncol = len(jours_utilises(inst)) * (inst["slots_per_day"] + 1)
    largeur = min(max(8, ncol * 0.11 + 2), 18)
    hauteur_une = max(2.8, nprof * 0.17 + 1.2)
    fig, axes = plt.subplots(n, 1, figsize=(largeur, hauteur_une * n + 0.6), squeeze=False)
    for ax, sol, nom, m in zip(axes[:, 0], sols, noms, metrs):
        dessiner_enseignants(ax, inst, sol, nom, m)
    legende(fig)
    fig.suptitle(f"Vue enseignants — {inst['instance_id']}", fontsize=11.5, color=TEXTE, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.03, 1, 0.97))
    fig.savefig(sortie, dpi=170)
    plt.close(fig)


def vue_salles(inst, sol, nom, sortie):
    S = inst["slots_per_day"]
    jours = inst["final_defence_days"]
    salles = [r["id"] for r in inst["rooms"]]
    dispos = {r["id"]: dispo(r) for r in inst["rooms"]}
    sup = {s["id"]: s["supervisor_id"] for s in inst["students"]}
    occ = {(x["room_id"], x["day"], x["slot"]): x for x in sol["sessions"] if x["phase"] == "final"}
    encadrants = sorted({sup[x["student_id"]] for x in occ.values()})
    pal = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
    peu = len(encadrants) <= len(pal)
    fig, ax = plt.subplots(figsize=(min(18, len(jours) * (S + 1) * 0.42 + 2), len(salles) * 0.65 + 1.6))
    for i, r in enumerate(salles):
        y = len(salles) - 1 - i
        for k, d in enumerate(jours):
            for s in range(S):
                x = k * (S + 1) + s
                if (r, d, s) in occ:
                    sess = occ[(r, d, s)]
                    e = sup[sess["student_id"]]
                    coul = pal[encadrants.index(e)] if peu else "#00b894"
                    ax.add_patch(Rectangle((x, y), 1, 1, facecolor=coul, edgecolor="white", linewidth=1))
                    ax.text(x + 0.5, y + 0.5, sess["student_id"].replace("S0", "").replace("S", ""),
                            ha="center", va="center", fontsize=6, color="white")
                else:
                    coul = "white" if (d, s) in dispos[r] else COUL["indispo"]
                    ax.add_patch(Rectangle((x, y), 1, 1, facecolor=coul, edgecolor="#e5e5e5", linewidth=0.6))
    for k, d in enumerate(jours):
        ax.text(k * (S + 1) + S / 2, len(salles) + 0.15, f"Jour {d}", ha="center", va="bottom", fontsize=8,
                color=TEXTE2)
    ax.set_yticks([len(salles) - 1 - i + 0.5 for i in range(len(salles))])
    ax.set_yticklabels(salles, fontsize=8, color=TEXTE2)
    ax.set_xticks([])
    ax.set_xlim(0, len(jours) * (S + 1))
    ax.set_ylim(0, len(salles) + 0.9)
    for c in ax.spines.values():
        c.set_visible(False)
    ax.tick_params(length=0)
    if peu:
        ax.legend(handles=[Patch(facecolor=pal[i], label=f"encadrant {e}") for i, e in enumerate(encadrants)],
                  loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=min(8, len(encadrants)), frameon=False,
                  fontsize=7.5)
    ax.set_title(f"Vue salles (finales) — {inst['instance_id']} — {nom}. Numéro = étudiant ; couleur = encadrant.",
                 fontsize=10, color=TEXTE, loc="left")
    fig.tight_layout()
    fig.savefig(sortie, dpi=170)
    plt.close(fig)


def resume(inst, sol, nom, metr):
    sup = {s["id"]: s["supervisor_id"] for s in inst["students"]}
    duos = Counter((x["president_id"], x["examiner_id"]) for x in sol["sessions"] if x["phase"] == "predefence")
    occ = occupation_enseignants(inst, sol)
    jours_par_prof = {t: len({d for d, _ in occ[t]}) for t in occ}
    charge = {t["id"]: len(occ.get(t["id"], {})) for t in inst["teachers"]}
    m = metr.get("metrics", {})
    n_fin = sum(1 for x in sol["sessions"] if x["phase"] == "final")
    lignes = [
        f"### {nom}",
        f"- Valide (validator.py) : {'oui' if metr.get('valid') else 'NON'} ; {len(sol['sessions'])} séances "
        f"({len(sol['sessions']) - n_fin} pré-soutenances, {n_fin} finales).",
        f"- f1 = {m.get('teacher_presence_days')} jours de présence cumulés "
        f"({len(occ)} enseignants mobilisés, {sum(jours_par_prof.values()) / max(len(occ), 1):.1f} jours en moyenne).",
        f"- f2 = {m.get('teacher_idle_slots')} créneaux d'attente.",
        f"- f3 = {m.get('teacher_load_range')} : charge de {min(charge.values())} à {max(charge.values())} séances.",
        f"- f4 = {m.get('supervisor_group_breaks')} ruptures de groupes d'encadrant.",
        f"- f5 = {m.get('distinct_jury_pairs')} duos distincts ; les plus utilisés : "
        + ", ".join(f"{p}/{e} ×{k}" for (p, e), k in duos.most_common(3)) + ".",
    ]
    return "\n".join(lignes)


def principal():
    p = argparse.ArgumentParser()
    p.add_argument("instance", type=Path)
    p.add_argument("solutions", type=Path, nargs="+")
    p.add_argument("--noms", nargs="+")
    p.add_argument("--sortie", type=Path, required=True, help="préfixe des fichiers produits")
    a = p.parse_args()
    noms = a.noms or [s.stem for s in a.solutions]
    inst = charger(a.instance)
    sols = [charger(s) for s in a.solutions]
    metrs = [metriques(a.instance, s) for s in a.solutions]
    a.sortie.parent.mkdir(parents=True, exist_ok=True)
    vue_enseignants(inst, sols, noms, metrs, a.sortie.with_name(a.sortie.name + "_vue_enseignants.png"))
    vue_salles(inst, sols[-1], noms[-1], a.sortie.with_name(a.sortie.name + "_vue_salles.png"))
    txt = [f"## Planning {inst['instance_id']}", ""] + [resume(inst, s, n, m) + "\n" for s, n, m in
                                                        zip(sols, noms, metrs)]
    a.sortie.with_name(a.sortie.name + "_resume.md").write_text("\n".join(txt), encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    principal()
