"""Vérification de bout en bout du TP (Q2, Q3.b, Q4.b, Q5.c, Q6.d).

Prérequis : Java 17+, USE 7.x (variable USE_HOME ou chemin par défaut),
Python 3 avec pyecore et lark, lanceur ATL compilé (outils/atl-runner/run-atl.ps1).

Usage : python verif/verifier.py
Chaque vérification affiche OK/ÉCHEC ; le code de sortie vaut 0 si tout passe.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

from lark import Lark
from pyecore.resources import ResourceSet, URI

ROOT = Path(__file__).resolve().parent.parent
TMP = ROOT / "verif" / "tmp"
USE_HOME = Path(os.environ.get("USE_HOME", r"C:\Users\la_no\tools\use\use-7.5.0"))
USE_BAT = USE_HOME / "bin" / "use.bat"
RUNNER = ROOT / "outils" / "atl-runner"

results = []
log_lines = []


def log(line=""):
    print(line)
    log_lines.append(line)


def report(name, ok, detail=""):
    results.append(ok)
    log(("  OK    " if ok else "  ÉCHEC ") + name + (f"  [{detail}]" if detail and not ok else ""))


# ---------------------------------------------------------------------------
# Outils USE
# ---------------------------------------------------------------------------

def run_use(model: Path, cmd_text: str) -> str:
    TMP.mkdir(exist_ok=True)
    cmd = TMP / "run.cmd"
    cmd.write_text(cmd_text, encoding="utf-8")
    out = subprocess.run(
        ["cmd", "/c", str(USE_BAT), "-nogui", str(model), str(cmd)],
        cwd=model.parent, stdin=subprocess.DEVNULL, capture_output=True)
    return (out.stdout.decode("utf-8", errors="replace")
            + out.stderr.decode("utf-8", errors="replace")).replace("\r\n", "\n")


def run_use_file(model: Path, cmd_file: Path) -> str:
    out = subprocess.run(
        ["cmd", "/c", str(USE_BAT), "-nogui", str(model), str(cmd_file)],
        cwd=model.parent, stdin=subprocess.DEVNULL, capture_output=True)
    return out.stdout.decode("utf-8", errors="replace").replace("\r\n", "\n")


def check_blocks(output: str):
    """Liste, pour chaque commande check, le dict invariant -> OK/FAILED."""
    blocks, current = [], None
    for line in output.splitlines():
        if line.strip() == "checking invariants...":
            current = {}
            blocks.append(current)
        m = re.search(r"checking invariant \(\d+\) `\w+::(\w+)': (OK|FAILED)", line)
        if m and current is not None:
            current[m.group(1)] = m.group(2)
    return blocks


def structure_errors(output: str):
    return [l for l in output.splitlines()
            if "Multiplicity constraint violation" in l or l.startswith("Error")]


def failed(block):
    return sorted(k for k, v in block.items() if v == "FAILED")


def eval_results(output: str):
    return re.findall(r"^-> (.*?) : (?:Boolean|Integer)$", output, re.MULTILINE)


def posix(p: Path) -> str:
    return str(p).replace("\\", "/")


# ---------------------------------------------------------------------------
# Modèles : chargement XMI (pyecore) et lecture des scripts .soil
# ---------------------------------------------------------------------------

def load_xmi(xmi: Path, *ecores: Path):
    rs = ResourceSet()
    for e in ecores:
        pkg = rs.get_resource(URI(str(e))).contents[0]
        rs.metamodel_registry[pkg.nsURI] = pkg
    return rs.get_resource(URI(str(xmi))).contents


def parse_soil(path: Path):
    """Interprète le sous-ensemble de SOIL utilisé (new, :=, insert)."""
    objects, links = {}, []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if m := re.match(r"!new (\w+)\('(\w+)'\)", line):
            objects[m.group(2)] = {"__class__": m.group(1)}
        elif m := re.match(r"!(\w+)\.(\w+) := (.*)$", line):
            raw = m.group(3)
            if raw.startswith("'"):
                val = raw[1:-1].replace("\\'", "'")
            elif raw in ("true", "false"):
                val = raw == "true"
            elif "::" in raw:
                val = raw.split("::")[1]
            else:
                val = int(raw)
            objects[m.group(1)][m.group(2)] = val
        elif m := re.match(r"!insert \((\w+), (\w+)\) into (\w+)", line):
            links.append((m.group(3), m.group(1), m.group(2)))
    return objects, links


def canon_backlog_from_soil(path: Path):
    objs, links = parse_soil(path)
    children = lambda assoc, parent: [c for (a, p, c) in links if a == assoc and p == parent]
    attrs = lambda o, names: tuple(objs[o].get(n) for n in names)
    backlogs = [o for o, v in objs.items() if v["__class__"] == "Backlog"]
    return [(objs[b]["name"], [
        (objs[e]["title"], [
            (attrs(s, ("id", "role", "want", "soThat", "priority", "estimate")),
             [attrs(c, ("givenClause", "whenClause", "thenClause")) for c in children("StoryCriteria", s)])
            for s in children("EpicStories", e)])
        for e in children("BacklogEpics", b)]) for b in backlogs]


def canon_backlog_from_xmi(xmi: Path):
    roots = load_xmi(xmi, ROOT / "userstories" / "userstories.ecore")
    return [(b.name, [
        (e.title, [
            ((s.id, s.role, s.want, s.soThat, s.priority.name, s.estimate),
             [(c.givenClause, c.whenClause, c.thenClause) for c in s.criteria])
            for s in e.stories])
        for e in b.epics]) for b in roots]


def xmi_backlog_to_soil(xmi: Path, soil: Path):
    """Traduit un backlog XMI (sortie ATL) en script SOIL chargeable par USE."""
    q = lambda s: "'" + s.replace("'", "\\'") + "'"
    lines = [f"-- Généré par verif/verifier.py à partir de {xmi.name} (sortie ATL)"]
    roots = load_xmi(xmi, ROOT / "userstories" / "userstories.ecore")
    ns = nc = 0
    for bi, b in enumerate(roots, 1):
        lines += [f"!new Backlog('b{bi}')", f"!b{bi}.name := {q(b.name)}"]
        for ei, e in enumerate(b.epics, 1):
            en = f"e{bi}_{ei}"
            lines += [f"!new Epic('{en}')", f"!{en}.title := {q(e.title)}",
                      f"!insert (b{bi}, {en}) into BacklogEpics"]
            for s in e.stories:
                ns += 1
                sn = f"us{ns}"
                lines += [f"!new UserStory('{sn}')", f"!{sn}.id := {q(s.id)}",
                          f"!{sn}.role := {q(s.role)}", f"!{sn}.want := {q(s.want)}",
                          f"!{sn}.soThat := {q(s.soThat)}",
                          f"!{sn}.priority := Priority::{s.priority.name}",
                          f"!{sn}.estimate := {s.estimate}"]
                for c in s.criteria:
                    nc += 1
                    cn = f"c{nc}"
                    lines += [f"!new AcceptanceCriterion('{cn}')",
                              f"!{cn}.givenClause := {q(c.givenClause)}",
                              f"!{cn}.whenClause := {q(c.whenClause)}",
                              f"!{cn}.thenClause := {q(c.thenClause)}",
                              f"!insert ({sn}, {cn}) into StoryCriteria"]
                lines.append(f"!insert ({en}, {sn}) into EpicStories")
    soil.write_text("\n".join(lines) + "\n", encoding="utf-8")


def soil_backlog_to_xmi(soil: Path, xmi: Path):
    """Produit la forme EMF (XMI) de l'oracle écrit à la main en SOIL.

    Sérialisation explicite (pyecore ignore unsettable et omettrait
    priority="High", valeur par défaut)."""
    from xml.sax.saxutils import quoteattr as qa
    out = ['<?xml version="1.0" encoding="UTF-8"?>']
    for name, epics in canon_backlog_from_soil(soil):
        out.append('<us:Backlog xmi:version="2.0" xmlns:xmi="http://www.omg.org/XMI" '
                   f'xmlns:us="http://hai919i/userstories" name={qa(name)}>')
        for title, stories in epics:
            out.append(f"  <epics title={qa(title)}>")
            for (sid, role, want, so, prio, est), crits in stories:
                out.append(f"    <stories id={qa(sid)} role={qa(role)} want={qa(want)} soThat={qa(so)} "
                           f'priority="{prio}" estimate="{est}">')
                for g, w, t in crits:
                    out.append(f"      <criteria givenClause={qa(g)} whenClause={qa(w)} thenClause={qa(t)}/>")
                out.append("    </stories>")
            out.append("  </epics>")
        out.append("</us:Backlog>")
    xmi.write_text("\n".join(out) + "\n", encoding="utf-8")


def m2t(soil: Path) -> str:
    """Évalue la M2T OCL (Backlog::toText) dans USE sur un backlog .soil."""
    out = run_use(ROOT / "userstories" / "userstories.use",
                  f"open {posix(soil)}\n?Backlog.allInstances()->any(true).toText()\n")
    m = re.search(r"-> '(.*)' : String", out, re.DOTALL)
    if not m:
        raise RuntimeError("évaluation de toText() impossible :\n" + out[-2000:])
    return m.group(1).replace("\r\n", "\n")


def run_atl(source: Path, target: Path):
    cp = ";".join([str(RUNNER / "target" / "classes")]
                  + [str(p) for p in (RUNNER / "lib").glob("*.jar")]
                  + [str(p) for p in (RUNNER / "target" / "deps").glob("*.jar")])
    out = subprocess.run(
        ["java", "-cp", cp, "RunAtl", str(ROOT / "atl" / "privacy2backlog.atl"),
         str(ROOT / "privacy" / "privacy.ecore"), str(ROOT / "userstories" / "userstories.ecore"),
         str(source), str(target)], capture_output=True, text=True)
    return out.returncode == 0, out.stdout + out.stderr


# ---------------------------------------------------------------------------
# Vérifications
# ---------------------------------------------------------------------------

def verif_q1_q2():
    log("Q1/Q2 - MM privacy, modèle BiblioVille, contraintes OCL")
    priv = ROOT / "privacy"
    # biblioville.xmi (EMF) et biblioville.soil (USE) décrivent le même modèle
    app = load_xmi(priv / "biblioville.xmi", priv / "privacy.ecore")[0]
    from_xmi = [(s.role, [(d.name, d.portable) for d in s.data], [r.kind.name for r in s.rights])
                for s in app.subjects]
    objs, links = parse_soil(priv / "biblioville.soil")
    sub = [c for (a, p, c) in links if a == "AppSubjects"]
    from_soil = [(objs[s]["role"],
                  [(objs[d]["name"], objs[d]["portable"]) for (a, p, d) in links if a == "SubjectData" and p == s],
                  [objs[r]["kind"] for (a, p, r) in links if a == "SubjectRights" and p == s]) for s in sub]
    report("biblioville.xmi (EMF) == biblioville.soil (USE)", from_xmi == from_soil)
    data_roots = load_xmi(priv / "biblioville.xmi", priv / "privacy.ecore")[1:]
    report("d1 et d4 : deux objets distincts nommés 'nom'",
           len(data_roots) == 5 and data_roots[0] is not data_roots[3]
           and data_roots[0].name == data_roots[3].name == "nom")

    model = priv / "privacy.use"
    out = run_use_file(model, priv / "tests" / "t0_biblioville_valide.cmd")
    b = check_blocks(out)
    report("BiblioVille satisfait les 3 invariants", len(b) == 1 and len(b[0]) == 3 and not failed(b[0])
           and not structure_errors(out), out[-800:])
    report("variante globale de Q2.2 fausse sur BiblioVille (piège de portée)", eval_results(out)[:1] == ["false"])
    report("Q2.1 est une implication (bibliothécaire : donnée portable sans Portability)",
           eval_results(out)[1:2] == ["true"])
    out = run_use_file(model, priv / "tests" / "t1_cx_portabilite.cmd")
    b = check_blocks(out)
    report("cx Q2.1 étape 1 (d4 portable) : aucun invariant violé", len(b) == 2 and failed(b[0]) == [])
    report("cx Q2.1 étape 2 : seule PortabiliteImpliqueDonneePortable violée",
           len(b) == 2 and failed(b[1]) == ["PortabiliteImpliqueDonneePortable"])
    b = check_blocks(run_use_file(model, priv / "tests" / "t2_cx_noms.cmd"))
    report("cx Q2.2 : seule NomsDeDonneesDistincts violée", failed(b[0]) == ["NomsDeDonneesDistincts"])
    b = check_blocks(run_use_file(model, priv / "tests" / "t3_cx_droits.cmd"))
    report("cx Q2.3 : seule DroitsDeTypesDistincts violée", failed(b[0]) == ["DroitsDeTypesDistincts"])


def verif_q3_q4():
    log("Q3.b/Q4.b - MM user stories, contraintes OCL, backlog manuel (oracle)")
    us = ROOT / "userstories"
    model = us / "userstories.use"
    out = run_use_file(model, us / "tests" / "t0_oracle_valide.cmd")
    b = check_blocks(out)
    report("oracle : 4 invariants satisfaits, structure correcte",
           len(b) == 1 and len(b[0]) == 4 and not failed(b[0]) and not structure_errors(out))
    report("oracle : 4 stories et 4 critères", eval_results(out) == ["4", "4"])
    manuel_xmi = us / "backlog_manuel.xmi"
    soil_backlog_to_xmi(us / "backlog_manuel.soil", manuel_xmi)
    report("oracle : backlog_manuel.xmi (EMF) == backlog_manuel.soil (USE)",
           canon_backlog_from_xmi(manuel_xmi) == canon_backlog_from_soil(us / "backlog_manuel.soil"))
    b = check_blocks(run_use_file(model, us / "tests" / "t1_contre_exemples.cmd"))
    report("contre-exemples : les 4 invariants sont violés",
           failed(b[0]) == sorted(["AuMoinsUnCritere", "EstimationStrictementPositive",
                                   "EpicNonVide", "IdentifiantsUniques"]))
    b = check_blocks(run_use_file(model, us / "tests" / "t2_sortie_subject2story.cmd"))
    report("sortie de Subject2Story (5.a) : C1 et C2 violées",
           failed(b[0]) == ["AuMoinsUnCritere", "EstimationStrictementPositive"])


def verif_q5():
    log("Q5.c - exécution ATL, conformité, comparaison avec l'oracle")
    atl_xmi = ROOT / "atl" / "backlog_atl.xmi"
    ok, atl_log = run_atl(ROOT / "privacy" / "biblioville.xmi", atl_xmi)
    report("privacy2backlog.atl compile et s'exécute (ATL 4.9 / EMFVM)", ok, atl_log[-800:])
    atl_soil = ROOT / "atl" / "backlog_atl.soil"
    xmi_backlog_to_soil(atl_xmi, atl_soil)
    out = run_use(ROOT / "userstories" / "userstories.use", f"open {posix(atl_soil)}\ncheck\n")
    b = check_blocks(out)
    report("modèle cible : 4 invariants de Q3.b satisfaits, structure correcte",
           len(b) == 1 and len(b[0]) == 4 and not failed(b[0]) and not structure_errors(out))
    oracle = canon_backlog_from_soil(ROOT / "userstories" / "backlog_manuel.soil")
    produit = canon_backlog_from_xmi(atl_xmi)
    report("backlog ATL == backlog manuel (attribut par attribut, ordre compris)", oracle == produit)
    if oracle != produit:
        import difflib
        print("\n".join(difflib.unified_diff(repr(oracle).split("), "), repr(produit).split("), "), lineterm="")))
    nb = sum(len(e[1]) for b in produit for e in b[1])
    report("4 user stories (une par Right)", nb == 4)

    # Généralité : autres modèles sources
    for name in ("fitclub", "cas_limites"):
        src = ROOT / "verif" / "modeles" / f"{name}.xmi"
        tgt = TMP / f"{name}_backlog.xmi"
        ok, atl_log = run_atl(src, tgt)
        soil = TMP / f"{name}_backlog.soil"
        if ok:
            xmi_backlog_to_soil(tgt, soil)
            b = check_blocks(run_use(ROOT / "userstories" / "userstories.use", f"open {posix(soil)}\ncheck\n"))
            ok = len(b) == 1 and not failed(b[0])
        report(f"généralité : ATL sur {name}.xmi -> modèle cible valide", ok, atl_log[-500:])


GRAMMAR = Lark((ROOT / "m2t" / "backlog.lark").read_text(encoding="utf-8"),
               parser="earley", lexer="dynamic_complete")


def verif_q6():
    log("Q6.d - M2T OCL et conformité du texte à la grammaire")
    texte = m2t(ROOT / "atl" / "backlog_atl.soil")
    (ROOT / "m2t" / "backlog.txt").write_text(texte, encoding="utf-8", newline="\n")
    report("texte produit (m2t/backlog.txt)", bool(texte))
    report("M2T(sortie ATL) == M2T(oracle)", texte == m2t(ROOT / "userstories" / "backlog_manuel.soil"))
    report("déterminisme : deux évaluations identiques", texte == m2t(ROOT / "atl" / "backlog_atl.soil"))
    try:
        tree = GRAMMAR.parse(texte)
        nstories = len(list(tree.find_data("story")))
        report("backlog.txt conforme à la grammaire (analyse Lark)", nstories == 4, f"{nstories} stories")
    except Exception as exc:  # noqa: BLE001
        report("backlog.txt conforme à la grammaire (analyse Lark)", False, str(exc)[:300])
    report("élision : « En tant qu’abonné » et « En tant que bibliothécaire »",
           "En tant qu’abonné," in texte and "En tant que bibliothécaire," in texte)
    us03 = texte.split("Story US-03")[1].split("Story US-04")[0]
    alors = [l for l in us03.splitlines() if l.strip().startswith("alors")][0]
    report("US-03 : seules nom et courriel exportées",
           alors.split(" : ")[1].startswith("nom, courriel (") and "historique des emprunts)" in alors)
    for name in ("fitclub", "cas_limites"):
        soil = TMP / f"{name}_backlog.soil"
        try:
            t = m2t(soil)
            GRAMMAR.parse(t)
            (TMP / f"{name}_backlog.txt").write_text(t, encoding="utf-8", newline="\n")
            ok = True
        except Exception as exc:  # noqa: BLE001
            ok, t = False, str(exc)
        report(f"généralité : texte de {name} conforme à la grammaire", ok, t[:300])
    # Textes hors langage : la grammaire doit les rejeter
    for label, bad in [("élision fautive « que abonné »", texte.replace("qu’abonné", "que abonné", 1)),
                       ("story sans critère", re.sub(r"    Critère d’acceptation :\n(.*\n){3}", "", texte, count=1)),
                       ("priorité inconnue", texte.replace("priorité : haute", "priorité : urgente", 1))]:
        try:
            GRAMMAR.parse(bad)
            report(f"grammaire rejette : {label}", False, "accepté à tort")
        except Exception:  # noqa: BLE001
            report(f"grammaire rejette : {label}", True)


if __name__ == "__main__":
    TMP.mkdir(exist_ok=True)
    verif_q1_q2()
    verif_q3_q4()
    verif_q5()
    verif_q6()
    log(f"\n{sum(results)}/{len(results)} vérifications réussies")
    (ROOT / "verif" / "resultats_verification.txt").write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    sys.exit(0 if all(results) else 1)
