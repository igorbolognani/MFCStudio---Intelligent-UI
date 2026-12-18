"""Rebuild an offline SQLite research database from the audited catalogue, without downloading papers."""
from argparse import ArgumentParser
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import runpy
import sqlite3

A = runpy.run_path(str(Path(__file__).with_name("advance-conventional-catalog.py")))
C = A["C"]
INDEX = C["INDEX"]
DATA, CATALOG = C["DATA"], C["OUTPUT"]
read, read_json = A["read"], A["read_json"]


def table(db, name, rows, declarations=None, constraints=()):
    if not rows:
        raise ValueError(f"No records for {name}")
    cols = list(rows[0])
    types = declarations or {}
    fields = [f'"{k}" {types.get(k, "TEXT")}' for k in cols] + list(constraints)
    db.execute(f'CREATE TABLE "{name}" ({", ".join(fields)})')
    binds = ", ".join("?" for _ in cols)
    db.executemany(f'INSERT INTO "{name}" VALUES ({binds})',
                   ([None if item[k] in (None, "NR", "") else item[k] for k in cols] for item in rows))


def original_link(pub):
    for name, prefix in [("pmcid", "https://pmc.ncbi.nlm.nih.gov/articles/"),
                         ("doi", "https://doi.org/"), ("pmid", "https://pubmed.ncbi.nlm.nih.gov/")]:
        if pub[name] != "NR":
            return prefix + pub[name].split()[0]
    return None


def consistency_checks(records):
    """Independent arithmetic using published central values. No replacement or imputation."""
    index = {}
    for item in records:
        k = item["doi"], item["system_family"], item["metric"]
        if k in index and k[0] in {"10.1016/j.apenergy.2020.115528", "10.1371/journal.pone.0136108",
                                    "10.1038/ismej.2013.217", "10.1002/jctb.7357", "10.1016/j.scitotenv.2023.165131"}:
            if k[2] == "peak_current_density" and k[0] == "10.1038/ismej.2013.217":
                continue  # These two sweeps are unrelated to the steady-state area check.
            raise ValueError(f"Ambiguous input for consistency check: {k}")
        index[k] = item
    checks = []

    def check(doi, name, reference, inputs, formula, estimate, unit, rule):
        linked = [index[doi, name, metric] for metric in inputs]
        observed = Decimal(reference)
        gap = (estimate / observed - 1) * 100
        checks.append(dict(article_key=linked[0]["article_key"], system=name, formula=formula,
                           evidence_ids=" ".join(x["id"] for x in linked), reference=str(observed),
                           calculated=str(estimate.quantize(Decimal("0.000001"))),
                           relative_difference_pct=str(gap.quantize(Decimal("0.01"))),
                           unit=unit, interpretation=rule))

    for (doi, name, metric), row in index.items():
        def number(field):
            return Decimal(index[doi, name, field]["value"])
        if doi == "10.1016/j.apenergy.2020.115528" and metric == "peak_power":
            check(doi, name, number("peak_power_density"), [metric, "peak_power_density"],
                  "P / 50 cm²", number(metric) / 50, "uW/cm2",
                  "Pico expresso por área e em valor absoluto. Contar uma única vez.")
        if doi == "10.1371/journal.pone.0136108" and metric == "voltage":
            check(doi, name, number("operating_power_density"),
                  [metric, "operating_current_density", "operating_power_density"],
                  "V × j", number(metric) * number("operating_current_density") / 1000, "mW/m2",
                  "Produto dos valores centrais. A média do produto pode diferir do produto das médias.")
        if doi == "10.1038/ismej.2013.217" and metric == "current":
            check(doi, name, 108, [metric, "operating_current_density"], "I / j",
                  number(metric) / number("operating_current_density"), "cm2",
                  "Área implícita em relação aos 108 cm² declarados. Conferir a base de área.")
        if doi == "10.1002/jctb.7357" and metric == "peak_current":
            check(doi, name, number("peak_power"), [metric, "peak_power"], "I² × 10 Ω",
                  number(metric) ** 2 * Decimal("0.01"), "mW",
                  "Verificar a unidade da Tabela 3 e se o pico corresponde à mesma carga de 10 Ω.")
        if doi == "10.1016/j.scitotenv.2023.165131" and metric == "peak_voltage":
            check(doi, name, number("power_density_uncertain"), [metric, "power_density_uncertain"],
                  "V² / (950 Ω × 0,01766 m²)", number(metric) ** 2 * 1000 / (950 * Decimal("0.01766")),
                  "mW/m2", "Verificar arredondamento da tensão e a distinção entre média e máximo.")
    return checks


def build(db, catalog=CATALOG):
    pubs = A["checked_catalogue"](catalog)
    INDEX["check"](catalog)
    arms = []
    INDEX["build_index"](catalog, arm_records=arms)
    aliases = {v.casefold(): r["key"] for r in pubs.values() for f in ("key", "doi", "pmcid", "pmid")
               for v in A["values"](r[f])}
    def key(ref):
        return ref if ref in pubs else aliases[ref.casefold()]

    db.execute("PRAGMA foreign_keys=ON")
    pubref = "TEXT NOT NULL REFERENCES publications(key)"
    armref = "TEXT NOT NULL REFERENCES arms(arm_id)"
    observations = read(catalog / "registered-observations.psv")
    supplemental = read(catalog / "context-observations.psv")
    acquisitions = read(catalog / "acquisition.psv")
    reviews = read(catalog / "reviews.psv")
    primary_links = {}
    evidence = []
    identities = {}
    for filename in ("sources.json", "targeted-sources.json", "methods-expansion/sources.json",
                     "external-expansion/sources.json"):
        for doc in read_json(DATA / filename):
            ref = doc.get("sample_id") or doc["source"]
            identity = doc.get("doi") or doc.get("pmcid") or doc.get("key")
            if identity:
                pub = key(identity)
            else:
                pub, = [k for k, row in pubs.items() if ref in row["evidence"].split()
                        and C["title_hash"](row["title"]) == C["title_hash"](doc["title"])]
            identities[ref] = pub
            url = doc.get("url") or doc.get("document", {}).get("url")
            if url and url.startswith("https://"):
                primary_links[pub] = url
    for filename in ("screening.psv", "targeted-screening.psv", "methods-expansion/reading-log.psv",
                     "external-expansion/screening.psv"):
        for item in read(DATA / filename):
            if item["decision"] == "prior_access":
                continue
            pub = identities[item["source"]] if "source" in item else key(item["key"])
            evidence.append(dict(article_key=pub, origin=filename, decision=item["decision"],
                                 scope=item.get("scope", "relevant_sections"), reason=item["reason"],
                                 locator=item.get("locator") or " · ".join(filter(None, [
                                     item.get("methods_location"), item.get("arm_outcome_location")])),
                                 source=item.get("url") or primary_links.get(pub) or original_link(pubs[pub]),
                                 families_considered=item.get("families")))
    for item in acquisitions:
        item["key"] = key(item["key"])
        if item["state"] == "identity_verified" and item["access_url"].startswith("https://"):
            primary_links[item["key"]] = item["access_url"]
    for item in reviews:
        pub = key(item["key"])
        primary_links[pub] = item["source"]
        evidence.append(dict(article_key=pub, origin="catalog/reviews.psv",
                             **{k: v for k, v in item.items() if k != "key"}))
    for arm in arms:
        if arm["arm_family"] == "NR":
            continue
        pub = arm["_pub_key"]
        evidence.append(dict(article_key=pub, origin=arm["_registry"] + "/arms.psv",
                             decision="admitted_F1_F6", scope="registered_arm", reason=arm["designation"],
                             locator=arm["locators"], source=primary_links.get(pub) or original_link(pubs[pub]),
                             families_considered=arm["arm_family"]))
    alerts = read(catalog / "editorial-alerts.psv")
    blocked = {r["key"]: "retracted" for r in alerts}
    blocked.update({r["notice_key"]: "notice" for r in alerts if r["notice_key"] != "NR"})
    for pub in pubs.values():
        pub.update(editorial=blocked.get(pub["key"]), link=primary_links.get(pub["key"]) or original_link(pub),
                   body=int(C["DOC"][pub["document"]] >= C["DOC"]["body_candidate"]),
                   confirmed=int(pub["document"] == "documented_integral"),
                   screened=int(pub["decisions"] != "unreviewed"),
                   methods=int(bool(A["values"](pub["reading_scopes"]) & C["FULL_METHODS"])),
                   admitted=int(pub["families"] != "NR"))
    table(db, "publications", list(pubs.values()), {
        "key": "TEXT PRIMARY KEY", **dict.fromkeys(("body", "confirmed", "screened", "methods", "admitted"), "INTEGER")})
    table(db, "editorial_alerts", alerts, {"key": pubref, "notice_key": "TEXT REFERENCES publications(key)"})
    table(db, "guide", [
        {"item": name, "description": desc} for name, desc in [
            ("coverage", "Contagens distintas por publicação. As cinco colunas são independentes."),
            ("publications", "Uma linha por publicação. Chave estável em key. NR na origem corresponde a NULL."),
            ("evidence", "Decisões, registros de origem e localização da evidência. O estado atual fica em publications."),
            ("comparison_review", "Triagem conservadora para revisão manual. Nenhum dado foi liberado para calibração."),
            ("measured_arms", "Uma linha por relato. arm_family identifica a configuração. families descreve o artigo."),
            ("normalized_value", "Conversão apenas de escala. Preserva área, volume, fase e estatística. Percentuais continuam em %."),
            ("normalized_spread_or_upper", "Limite superior para reported_range. Nos demais casos, dispersão como publicada."),
            ("related_group", "Repetição ou dependência possível. Conferir antes de agregar resultados."),
            ("context", "Relatos adicionais fora da seleção de controles, inclusive de artigos pendentes ou admitidos."),
            ("consistency_checks", "Cálculos de conferência. Desvio percentual igual a 100 × (calculado / referência − 1)."),
            ("series", "Metadados e incerteza de digitalização de cada curva. Não substitui o erro experimental."),
            ("curve_data", "Uma linha por série, ponto e variável y. Dois canais no mesmo instante contam um ponto."),
            ("control_gaps", "Controles históricos que exigem acesso, leitura, extração ou revisão dos valores."),
            ("first_actions", "Uma tarefa prioritária por publicação elegível nas filas. A posição é a da fila original."),
            ("queues", "Filas completas, com sobreposição. worklist exclui retratações e avisos verificados."),
            ("editorial_alerts", "Alertas verificados individualmente. Ausência de alerta não garante validade editorial."),
            ("acquisitions", "Recibos e tentativas. web_text registra texto renderizado, sem redistribuição do artigo.")]],
          {"item": "TEXT PRIMARY KEY"})
    table(db, "acquisitions", acquisitions, {"key": pubref, "bytes": "INTEGER"}, ["UNIQUE(key,route_group)"])
    table(db, "evidence", evidence, {"article_key": pubref})
    table(db, "review_history", read(catalog / "review-history.psv"), {"key": pubref})
    table(db, "arms", arms, {"arm_id": "TEXT PRIMARY KEY", "_pub_key": pubref})
    table(db, "families", [dict(zip(("liquid_domains", "acceptor", "feed", "anode_form", "cathode_active",
                                    "feeding"), fields), code=code)
                           for fields, code in C["METHOD"]["FAMILY_KEYS"].items()], {"code": "TEXT PRIMARY KEY"})
    for obs in supplemental:
        obs.update(article_key=key(obs["doi"]), **INDEX["normalized"](obs))
    numeric = {"id": "TEXT PRIMARY KEY", "normalized_value": "REAL", "normalized_spread_or_upper": "REAL"}
    table(db, "observations", observations, {**numeric, "arm_id": armref})
    table(db, "context", supplemental, {**numeric, "article_key": pubref})
    table(db, "consistency_checks", consistency_checks(supplemental),
          {"article_key": pubref, **dict.fromkeys(("reference", "calculated", "relative_difference_pct"), "REAL")})
    table(db, "queues", [dict(queue=name, position=i, article_key=p["key"])
                         for name, rows in A["queues"](pubs.values()).items()
                         for i, p in enumerate(sorted(rows, key=lambda x: A["stage_rank"](name, x)), 1)],
          {"article_key": pubref, "position": "INTEGER"}, ["PRIMARY KEY(queue,position)", "UNIQUE(queue,article_key)"])
    series, points = [], []
    for path in sorted(DATA.rglob("series-*.json")):
        curve = read_json(path)
        coords = curve.pop("points")
        if "pixels" in curve and C["METHOD"]["digitize"](curve) != coords:
            raise ValueError(f"Digitized series does not match points: {path.name}")
        axes = [k for k in coords[0] if k != "chart_index"]
        series.append(dict(series_id=path.stem, arm_id=curve["arm_id"], locator=curve["locator"],
                           status=curve.get("use", curve.get("status")), basis=curve.get("basis"),
                           document_sha256=curve["document_sha256"],
                           metadata=json.dumps(curve, ensure_ascii=False)))
        for i, p in enumerate(coords):
            for axis in axes[1:]:
                errors = curve.get("digitization_uncertainty", {})
                points.append(dict(series_id=path.stem, point=i + 1, x_axis=axes[0], x=p[axes[0]],
                                   y_axis=axis, y=p[axis], x_uncertainty=errors.get(axes[0]),
                                   y_uncertainty=errors.get(axis)))
    table(db, "series", series, {"arm_id": armref, "series_id": "TEXT PRIMARY KEY"})
    table(db, "coordinates", points,
          {"series_id": "TEXT REFERENCES series(series_id)", "point": "INTEGER",
           **dict.fromkeys(("x", "y", "x_uncertainty", "y_uncertainty"), "REAL")},
          ["PRIMARY KEY(series_id,point,y_axis)"])
    db.executescript("""
        CREATE INDEX ix_evidence_key ON evidence(article_key);
        CREATE INDEX ix_arms_key ON arms(_pub_key);
        CREATE INDEX ix_obs_arm ON observations(arm_id);
        CREATE INDEX ix_context_key ON context(article_key);
        CREATE INDEX ix_publications_doi ON publications(doi);
        CREATE VIEW coverage AS SELECT COUNT(*) AS publications, SUM(body) AS recovered,
          SUM(confirmed) AS confirmed, SUM(screened) AS screened, SUM(methods) AS methods,
          SUM(admitted) AS admitted FROM publications;
        CREATE VIEW measured_arms AS SELECT a._pub_key AS article_key, a.lineage, o.*, p.link
          FROM observations o JOIN arms a USING(arm_id) JOIN publications p ON a._pub_key=p.key;
        CREATE VIEW comparison_review AS SELECT o.* FROM measured_arms o
          JOIN publications p ON o.article_key=p.key
          WHERE p.methods=1 AND p.confirmed=1 AND p.admitted=1 AND p.editorial IS NULL
          AND o.arm_family IS NOT NULL AND o.review_flags='context_only' AND o.status='context_only';
        CREATE VIEW missing_scalars AS SELECT p.key, p.doi, p.title, p.families, p.link,
          (SELECT count(*) FROM series s JOIN arms a USING(arm_id) WHERE a._pub_key=p.key) AS curves
          FROM publications p WHERE p.admitted=1 AND NOT EXISTS
          (SELECT 1 FROM measured_arms o WHERE o.article_key=p.key AND o.arm_family IS NOT NULL);
        CREATE VIEW curve_data AS SELECT a._pub_key AS article_key, s.arm_id, s.status, s.locator,
          c.* FROM coordinates c JOIN series s USING(series_id) JOIN arms a USING(arm_id);
        CREATE VIEW worklist AS SELECT q.queue,q.position,p.key,p.title,p.link,p.document,
          p.decisions,p.reading_scopes,p.machine_signals FROM queues q
          JOIN publications p ON q.article_key=p.key WHERE p.editorial IS NULL ORDER BY q.queue,q.position;
        CREATE VIEW control_coverage AS SELECT p.key, p.doi, p.title, p.families, p.confirmed, p.methods,
          count(DISTINCT o.id) AS records, count(DISTINCT CASE WHEN o.review_flags='context_only'
          THEN o.id END) AS context_without_extra_flags, p.link
          FROM publications p LEFT JOIN measured_arms o ON o.article_key=p.key AND o.arm_family IS NOT NULL
          WHERE p.admitted=1 GROUP BY p.key;
        CREATE VIEW control_gaps AS SELECT * FROM control_coverage
          WHERE confirmed=0 OR methods=0 OR records=0 OR context_without_extra_flags=0;
        CREATE VIEW first_actions AS
          SELECT q.* FROM worklist q JOIN publications p ON q.key=p.key
          WHERE (q.queue='recover' AND p.body=0) OR q.queue='confirm' OR q.queue='screen'
          OR (q.queue='methods' AND p.screened=1 AND p.decisions NOT LIKE '%exclude%')
          OR (q.queue='admission' AND p.screened=1 AND p.methods=1 AND p.decisions NOT LIKE '%exclude%');
        CREATE VIEW review_needed AS SELECT article_key, id, 'arm' AS origin, review_flags, notes
          FROM measured_arms WHERE review_flags!='context_only'
          UNION ALL SELECT article_key,id,'context',status,notes FROM context WHERE status='quality_hold';
    """)
    summary = read_json(catalog / "coverage.json")
    expected = [len(pubs)] + [summary["counts"][f] for f in C["REQUIRED_COVERAGE"]]
    if list(db.execute("SELECT * FROM coverage").fetchone()) != expected:
        raise ValueError("Database coverage differs from audited catalogue")
    if db.execute("""SELECT count(*) FROM publications p WHERE p.screened=1
                     AND NOT EXISTS (SELECT 1 FROM evidence e WHERE p.key=e.article_key)""").fetchone()[0]:
        raise ValueError("Missing explanation for a screened publication")
    if db.execute("PRAGMA foreign_key_check").fetchall() or db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
        raise ValueError("SQLite integrity check failed")


def export(path):
    if path.exists():
        raise FileExistsError(path)
    with TemporaryDirectory(dir=path.parent) as temp:
        target = Path(temp) / "catalog.sqlite"
        db = sqlite3.connect(target)
        try:
            build(db)
            db.commit()
        finally:
            db.close()
        target.rename(path)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    export(parser.parse_args().output)
