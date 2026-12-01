"""
analyse_resultats_membre5.py  --  Lots L12 (analyse des résultats) et L13 (tableaux et graphiques).

Entrée  : le fichier de résultats de la campagne (une ligne par exécution).
          Par défaut results/resultats.csv s'il existe, sinon analyses_membre4/resultats_valides.csv.
          Les colonnes de temps (total_seconds, ...) sont utilisées si elles sont présentes.
Sortie  : analyses_membre5/
          - tableau_validite.csv            taux de validité et statuts d'arrêt par méthode et par taille
          - tableau_criteres_par_taille.csv médiane [min ; max] de f1..f5 par méthode et par taille
          - tableau_par_instance.csv        glouton vs médiane du recuit, instance par instance
          - tableau_victoires.csv           nombre d'instances où le recuit est meilleur / égal / moins bon
          - tableau_graines.csv             dispersion du recuit entre les graines 0 à 4
          - synthese.md                     tous les tableaux en Markdown, prêts pour le rapport
          - fig1..fig4 *.png                graphiques

Règles appliquées (document de cadrage, section 6) :
  - comparaison critère par critère, jamais par un score agrégé ;
  - comparaison seulement sur les instances où les deux méthodes ont une solution valide (nombre indiqué) ;
  - pour une méthode stochastique, on résume d'abord les 5 graines d'une instance par leur médiane,
    puis on agrège sur les instances ;
  - gain relatif = (glouton - recuit) / max(glouton, 1)  (plancher 1, comme l'option A de normalisation).

Usage :
    python analyse_resultats_membre5.py
    python analyse_resultats_membre5.py --resultats results/resultats.csv --sortie analyses_membre5
Dépendances : pandas, matplotlib.
"""
import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

RACINE = Path(__file__).resolve().parent

CRITERES = [
    "teacher_presence_days",
    "teacher_idle_slots",
    "teacher_load_range",
    "supervisor_group_breaks",
    "distinct_jury_pairs",
]
COURT = dict(zip(CRITERES, ["f1", "f2", "f3", "f4", "f5"]))
LIBELLE = {
    "f1": "f1 jours de présence",
    "f2": "f2 créneaux d'attente",
    "f3": "f3 écart de charge",
    "f4": "f4 ruptures encadrant",
    "f5": "f5 duos de jury",
}
METHODES = {"greedy": "Glouton", "sa": "Recuit simulé"}
TAILLES = ["small", "medium", "large"]
NOM_TAILLE = {"small": "Petite", "medium": "Moyenne", "large": "Grande"}

# Palette de référence (validée daltonisme) : glouton = orange, recuit = bleu ; tailles = bleu, orange, aqua.
COUL_METHODE = {"greedy": "#f47230", "sa": "#257de0"}
COUL_TAILLE = {"small": "#257de0", "medium": "#f47230", "large": "#00b894"}
TEXTE, TEXTE2, GRILLE = "#191919", "#666666", "#e5e5e5"


# ---------------------------------------------------------------------------
# Lecture
# ---------------------------------------------------------------------------
def lire(chemin: Path, manifeste: Path) -> pd.DataFrame:
    d = pd.read_csv(chemin, encoding="utf-8-sig")
    d["valid"] = d["valid"].astype(str).str.strip().str.lower().isin({"true", "1", "yes", "oui"})
    d = d.rename(columns=COURT)
    for f in COURT.values():
        d[f] = pd.to_numeric(d[f], errors="coerce")
    m = pd.read_csv(manifeste)[["instance_id", "size", "students", "sessions", "teachers", "rooms"]]
    d = d.merge(m, on="instance_id", how="left")
    d["num"] = d["instance_id"].str.split("_").str[1].astype(int)
    d["ordre_taille"] = d["size"].map({t: i for i, t in enumerate(TAILLES)})
    return d.sort_values(["ordre_taille", "num", "method", "seed"]).reset_index(drop=True)


def fmt_med(serie) -> str:
    s = serie.dropna()
    if s.empty:
        return "—"
    med = s.median()
    med_txt = f"{med:.0f}" if float(med).is_integer() else f"{med:.1f}"
    return f"{med_txt} [{s.min():.0f} ; {s.max():.0f}]"


def pct(x) -> str:
    return f"{x * 100:+.0f} %" if pd.notna(x) else "—"


# ---------------------------------------------------------------------------
# Tableaux
# ---------------------------------------------------------------------------
def tableau_validite(d):
    lignes = []
    for meth in [m for m in METHODES if m in set(d.method)]:
        for taille in TAILLES + ["total"]:
            x = d[d.method == meth] if taille == "total" else d[(d.method == meth) & (d["size"] == taille)]
            if x.empty:
                continue
            ligne = {
                "Méthode": METHODES[meth],
                "Taille": "Total" if taille == "total" else NOM_TAILLE[taille],
                "Exécutions": len(x),
                "Valides": int(x.valid.sum()),
                "Taux de validité": f"{100 * x.valid.mean():.0f} %",
                "Arrêt FEASIBLE": int((x.stop_status == "FEASIBLE").sum()),
                "Arrêt TIMEOUT": int((x.stop_status == "TIMEOUT").sum()),
                "Autres statuts": int((~x.stop_status.isin(["FEASIBLE", "TIMEOUT"])).sum()),
            }
            if "total_seconds" in x:
                ligne["Temps médian (s)"] = f"{x.total_seconds.median():.2f}"
                ligne["Temps max (s)"] = f"{x.total_seconds.max():.2f}"
            lignes.append(ligne)
    return pd.DataFrame(lignes)


def medianes_par_instance(d):
    """Une ligne par (instance, méthode) : médiane des graines valides."""
    v = d[d.valid]
    g = v.groupby(["instance_id", "method"])
    res = g[list(COURT.values())].median()
    res["n_valides"] = g.size()
    res = res.reset_index().merge(
        d.drop_duplicates("instance_id")[["instance_id", "size", "students", "sessions", "ordre_taille", "num"]],
        on="instance_id",
    )
    return res.sort_values(["ordre_taille", "num", "method"]).reset_index(drop=True)


def tableau_criteres_par_taille(med):
    lignes = []
    for taille in TAILLES + ["total"]:
        for meth in [m for m in METHODES if m in set(med.method)]:
            x = med[med.method == meth] if taille == "total" else med[(med.method == meth) & (med["size"] == taille)]
            ligne = {"Taille": "Toutes" if taille == "total" else NOM_TAILLE[taille],
                     "Méthode": METHODES[meth], "Instances": len(x)}
            for f in COURT.values():
                ligne[f] = fmt_med(x[f])
            lignes.append(ligne)
    return pd.DataFrame(lignes)


def tableau_par_instance(med):
    g = med[med.method == "greedy"].set_index("instance_id")
    s = med[med.method == "sa"].set_index("instance_id")
    communs = g.index.intersection(s.index)
    t = pd.DataFrame(index=communs)
    t["taille"] = g.loc[communs, "size"]
    t["etudiants"] = g.loc[communs, "students"]
    t["seances"] = g.loc[communs, "sessions"]
    t["graines_valides_sa"] = s.loc[communs, "n_valides"].astype(int)
    for f in COURT.values():
        t[f"{f}_glouton"] = g.loc[communs, f]
        t[f"{f}_recuit_med"] = s.loc[communs, f]
        t[f"{f}_gain"] = (g.loc[communs, f] - s.loc[communs, f]) / g.loc[communs, f].clip(lower=1)
    return t


def tableau_victoires(par_inst):
    lignes = []
    for taille in TAILLES + ["total"]:
        x = par_inst if taille == "total" else par_inst[par_inst.taille == taille]
        for f in COURT.values():
            g, s = x[f"{f}_glouton"], x[f"{f}_recuit_med"]
            lignes.append({
                "Taille": "Toutes" if taille == "total" else NOM_TAILLE[taille],
                "Critère": LIBELLE[f],
                "Instances comparées": len(x),
                "Recuit meilleur": int((s < g).sum()),
                "Égalité": int((s == g).sum()),
                "Recuit moins bon": int((s > g).sum()),
                "Gain médian": pct(x[f"{f}_gain"].median()),
                "Gain min": pct(x[f"{f}_gain"].min()),
                "Gain max": pct(x[f"{f}_gain"].max()),
            })
    return pd.DataFrame(lignes)


def domine(a, b):
    return all(x <= y for x, y in zip(a, b)) and any(x < y for x, y in zip(a, b))


def tableau_graines(d):
    """Pour chaque instance : dispersion du recuit entre graines et nombre d'exécutions qui dominent le glouton."""
    v = d[d.valid]
    g = v[v.method == "greedy"].set_index("instance_id")
    lignes = []
    for inst, x in v[v.method == "sa"].groupby("instance_id", sort=False):
        if inst not in g.index:
            continue
        ref = tuple(g.loc[inst, list(COURT.values())])
        ligne = {"instance_id": inst, "taille": x["size"].iloc[0], "graines_valides": len(x),
                 "timeouts": int((x.stop_status == "TIMEOUT").sum())}
        for f in COURT.values():
            ligne[f"{f}_min"] = x[f].min()
            ligne[f"{f}_max"] = x[f].max()
            ligne[f"{f}_etendue_rel"] = (x[f].max() - x[f].min()) / max(x[f].median(), 1)
        ligne["domine_glouton"] = sum(domine(tuple(r), ref) for r in x[list(COURT.values())].itertuples(index=False))
        ligne["domine_par_glouton"] = sum(domine(ref, tuple(r)) for r in x[list(COURT.values())].itertuples(index=False))
        lignes.append(ligne)
    t = pd.DataFrame(lignes)
    t["ordre"] = t.taille.map({k: i for i, k in enumerate(TAILLES)})
    t["num"] = t.instance_id.str.split("_").str[1].astype(int)
    return t.sort_values(["ordre", "num"]).drop(columns=["ordre", "num"]).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Graphiques
# ---------------------------------------------------------------------------
def style_axes(ax):
    for cote in ("top", "right"):
        ax.spines[cote].set_visible(False)
    for cote in ("left", "bottom"):
        ax.spines[cote].set_color(TEXTE2)
    ax.tick_params(colors=TEXTE2, labelsize=9)
    ax.yaxis.grid(True, color=GRILLE, linewidth=0.8)
    ax.set_axisbelow(True)


def fig_gain_par_critere(par_inst, sortie):
    fig, ax = plt.subplots(figsize=(9, 4.6))
    largeur = 0.26
    fs = list(COURT.values())
    for k, taille in enumerate(TAILLES):
        x = par_inst[par_inst.taille == taille]
        vals = [100 * x[f"{f}_gain"].median() for f in fs]
        pos = [i + (k - 1) * (largeur + 0.02) for i in range(len(fs))]
        barres = ax.bar(pos, vals, largeur, color=COUL_TAILLE[taille], label=f"{NOM_TAILLE[taille]} ({len(x)} inst.)",
                        edgecolor="white", linewidth=1.5)
        for b, v in zip(barres, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + (1.5 if v >= 0 else -4.5), f"{v:.0f}",
                    ha="center", fontsize=8, color=TEXTE)
    ax.axhline(0, color=TEXTE2, linewidth=1)
    ax.set_xticks(range(len(fs)))
    ax.set_xticklabels([LIBELLE[f] for f in fs], fontsize=9, color=TEXTE)
    ax.set_ylabel("Gain médian du recuit sur le glouton (%)", color=TEXTE, fontsize=9)
    ax.set_title("Gain médian du recuit simulé par rapport au glouton, par critère et par taille",
                 fontsize=11, color=TEXTE, loc="left")
    style_axes(ax)
    ax.legend(frameon=False, fontsize=9, loc="upper right", ncol=3)
    ax.set_ylim(min(-10, ax.get_ylim()[0]), 110)
    fig.text(0.01, 0.01, "Gain = (glouton − médiane des 5 graines) / glouton. Positif = le recuit fait mieux "
                         "(tous les critères sont à minimiser).", fontsize=7.5, color=TEXTE2)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(sortie / "fig1_gain_par_critere_et_taille.png", dpi=170)
    plt.close(fig)


def fig_ratio_boite(d, sortie):
    v = d[d.valid]
    g = v[v.method == "greedy"].set_index("instance_id")
    s = v[v.method == "sa"].copy()
    fs = list(COURT.values())
    fig, ax = plt.subplots(figsize=(9, 4.6))
    donnees = []
    for f in fs:
        ref = s.instance_id.map(g[f]).clip(lower=1)
        donnees.append((s[f] / ref).dropna().values)
    bp = ax.boxplot(donnees, widths=0.5, patch_artist=True, showfliers=True,
                    medianprops=dict(color=TEXTE, linewidth=2),
                    flierprops=dict(marker="o", markersize=5, markerfacecolor=TEXTE2,
                                    markeredgecolor="white"),
                    whiskerprops=dict(color=TEXTE2), capprops=dict(color=TEXTE2))
    for b in bp["boxes"]:
        b.set(facecolor="#cfe2f8", edgecolor=COUL_METHODE["sa"], linewidth=1.5)
    ax.axhline(1, color=COUL_METHODE["greedy"], linewidth=1.5, linestyle="--")
    ax.text(5.45, 1.02, "niveau du glouton", color=TEXTE2, fontsize=8, ha="right", va="bottom")
    ax.set_xticks(range(1, 6))
    ax.set_xticklabels([LIBELLE[f] for f in fs], fontsize=9, color=TEXTE)
    ax.set_ylabel("Recuit / glouton (même instance)", color=TEXTE, fontsize=9)
    ax.set_title(f"Les {len(s)} exécutions du recuit rapportées au glouton (< 1 = mieux)",
                 fontsize=11, color=TEXTE, loc="left")
    style_axes(ax)
    fig.text(0.01, 0.01, "Une boîte par critère : médiane, quartiles et valeurs extrêmes des 30 instances × 5 graines. "
                         "Glouton plancher 1 (f2 = 0 sur small_04).", fontsize=7.5, color=TEXTE2)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(sortie / "fig2_ratio_recuit_sur_glouton.png", dpi=170)
    plt.close(fig)


def fig_effet_taille(med, sortie):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.3))
    for ax, f in zip(axes, ["f1", "f5"]):
        for meth in ["greedy", "sa"]:
            x = med[med.method == meth]
            ax.scatter(x.sessions, x[f], s=42, color=COUL_METHODE[meth], edgecolor="white", linewidth=1.2,
                       label=METHODES[meth] + (" (médiane des graines)" if meth == "sa" else ""), zorder=3)
        ax.set_xlabel("Séances à planifier dans l'instance", color=TEXTE, fontsize=9)
        ax.set_title(LIBELLE[f], fontsize=10.5, color=TEXTE, loc="left")
        style_axes(ax)
        ax.xaxis.grid(True, color=GRILLE, linewidth=0.8)
    axes[0].legend(frameon=False, fontsize=8.5, loc="upper left")
    fig.suptitle("Effet de la taille : les critères croissent avec l'instance, l'écart entre méthodes aussi",
                 fontsize=11, color=TEXTE, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(sortie / "fig3_effet_de_la_taille.png", dpi=170)
    plt.close(fig)


def fig_graines(d, sortie):
    """f1 de chaque graine rapporté au glouton, instance par instance : montre la stabilité et les échecs."""
    v = d[d.valid]
    g = v[v.method == "greedy"].set_index("instance_id")
    s = v[v.method == "sa"]
    ordre = list(dict.fromkeys(d.instance_id))
    fig, axes = plt.subplots(2, 1, figsize=(11, 6), sharex=True)
    for ax, f in zip(axes, ["f1", "f4"]):
        for i, inst in enumerate(ordre):
            x = s[s.instance_id == inst]
            r = x[f] / max(g.loc[inst, f], 1)
            to = x.stop_status == "TIMEOUT"
            ax.plot([i, i], [r.min(), r.max()], color="#9fc3ee", linewidth=3, zorder=2, solid_capstyle="round")
            ax.scatter([i] * int((~to).sum()), r[~to], s=22, color=COUL_METHODE["sa"], edgecolor="white",
                       linewidth=0.8, zorder=3)
            ax.scatter([i] * int(to.sum()), r[to], s=46, marker="X", color=COUL_METHODE["greedy"],
                       edgecolor="white", linewidth=0.8, zorder=4)
        ax.axhline(1, color=COUL_METHODE["greedy"], linestyle="--", linewidth=1.2)
        ax.set_ylabel(f"{LIBELLE[f]}\nrecuit / glouton", color=TEXTE, fontsize=8.5)
        style_axes(ax)
        for frontiere in (9.5, 19.5):
            ax.axvline(frontiere, color=GRILLE, linewidth=1.2)
    axes[1].set_xticks(range(len(ordre)))
    axes[1].set_xticklabels([o.replace("small_", "S").replace("medium_", "M").replace("large_", "L") for o in ordre],
                            fontsize=8, color=TEXTE2)
    axes[0].scatter([], [], s=22, color=COUL_METHODE["sa"], label="graine arrêtée normalement")
    axes[0].scatter([], [], s=46, marker="X", color=COUL_METHODE["greedy"], label="graine en TIMEOUT")
    axes[0].legend(frameon=False, fontsize=8.5, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2)
    fig.suptitle("Stabilité entre les graines 0 à 4 (S = petite, M = moyenne, L = grande ; < 1 = mieux que le glouton)",
                 fontsize=11, color=TEXTE, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(sortie / "fig4_stabilite_entre_graines.png", dpi=170)
    plt.close(fig)


# ---------------------------------------------------------------------------
def principal():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    defaut = RACINE / "results" / "resultats.csv"
    if not defaut.exists():
        defaut = RACINE / "analyses_membre4" / "resultats_valides.csv"
    p.add_argument("--resultats", type=Path, default=defaut)
    p.add_argument("--manifeste", type=Path, default=RACINE / "data" / "manifest.csv")
    p.add_argument("--sortie", type=Path, default=RACINE / "analyses_membre5")
    a = p.parse_args()
    a.sortie.mkdir(parents=True, exist_ok=True)

    d = lire(a.resultats, a.manifeste)
    med = medianes_par_instance(d)
    validite = tableau_validite(d)
    par_taille = tableau_criteres_par_taille(med)
    par_inst = tableau_par_instance(med)
    victoires = tableau_victoires(par_inst)
    graines = tableau_graines(d)

    validite.to_csv(a.sortie / "tableau_validite.csv", index=False)
    par_taille.to_csv(a.sortie / "tableau_criteres_par_taille.csv", index=False)
    par_inst.round(4).to_csv(a.sortie / "tableau_par_instance.csv")
    victoires.to_csv(a.sortie / "tableau_victoires.csv", index=False)
    graines.round(4).to_csv(a.sortie / "tableau_graines.csv", index=False)

    fig_gain_par_critere(par_inst, a.sortie)
    fig_ratio_boite(d, a.sortie)
    fig_effet_taille(med, a.sortie)
    fig_graines(d, a.sortie)

    # Synthèse Markdown
    n_sa = int((d.method == "sa").sum())
    domin = int(graines.domine_glouton.sum())
    domin_par = int(graines.domine_par_glouton.sum())
    inst_tab = pd.DataFrame({
        "Instance": par_inst.index,
        "Séances": par_inst.seances.astype(int).values,
        **{f"{f} glouton → recuit": [f"{gv:.0f} → {sv:g}" for gv, sv in
                                     zip(par_inst[f"{f}_glouton"], par_inst[f"{f}_recuit_med"])]
           for f in COURT.values()},
    })
    disp = graines[["instance_id", "timeouts", "f1_min", "f1_max", "f4_min", "f4_max", "f5_min", "f5_max",
                    "domine_glouton", "domine_par_glouton"]]
    md = [
        "# Synthèse automatique des résultats (membre 5)",
        "",
        f"Source : `{a.resultats.relative_to(RACINE) if a.resultats.is_relative_to(RACINE) else a.resultats}` — "
        f"{len(d)} exécutions, {int(d.valid.sum())} valides.",
        "",
        "## 1. Validité et statuts d'arrêt", "", validite.to_markdown(index=False), "",
        "## 2. Critères par taille (médiane [min ; max] sur les instances ; recuit = médiane des 5 graines)", "",
        par_taille.to_markdown(index=False), "",
        "## 3. Comparaison critère par critère avec la référence", "",
        f"Instances où les deux méthodes ont une solution valide : {len(par_inst)} / 30.", "",
        victoires.to_markdown(index=False), "",
        f"Dominance de Pareto exécution par exécution : {domin} des {n_sa} exécutions du recuit dominent le "
        f"glouton (aucun critère pire, au moins un meilleur) ; {domin_par} sont dominées par lui.", "",
        "## 4. Détail par instance (glouton → médiane du recuit)", "", inst_tab.to_markdown(index=False), "",
        "## 5. Dispersion entre les graines 0 à 4", "", disp.to_markdown(index=False), "",
    ]
    (a.sortie / "synthese.md").write_text("\n".join(md), encoding="utf-8")
    print(f"Analyse écrite dans {a.sortie}")


if __name__ == "__main__":
    principal()
