"""A curated taxonomy. IDs and original alias strings survive vocabulary changes."""
import re
import unicodedata

from .store import check, dump, now, one, rows, uid

# Topic / facet / controlled terms. Alternate spellings follow a slash.
TREE = {
    "Economics": {
        "Monetary policy": "Interest rates/policy rates/federal funds rate|Inflation/price stability|Central banks|Quantitative easing/QE|Monetary tightening|Disinflation|Inflation expectations|Forward guidance|Exchange rates",
        "Growth & cycles": "Productivity|Unemployment|Recession|Labor markets/labour markets|Wages|Demand|Supply shocks|Investment|Economic growth/GDP|Soft landing",
        "Finance": "Capital flows|Debt|Liquidity|Bank failures|Financial stability|Credit|Bank regulation|Reserve currencies",
        "Trade": "Tariffs/duties|Free trade|Decoupling|De-risking/derisking|Export controls|Supply chains/supply chain|Offshoring|Trade deficits|Market access|Sanctions|Protectionism|Subsidies",
    },
    "Geopolitics": {
        "Security": "National security|Deterrence|Alliances|Maritime security|Arms control|Defense spending|Cybersecurity|Critical infrastructure|Economic security",
        "Diplomacy": "Negotiations|Treaties|Multilateralism|Sovereignty|International cooperation|Strategic competition|Development aid|Global governance",
        "Asia Pacific": "China/PRC/中国|Japan/日本|Taiwan/台灣|South Korea/한국|India|Vietnam|Australia|Singapore|South China Sea|Indo-Pacific|Southeast Asia",
        "Other regions": "United States/USA/U.S.|Europe|Ukraine|Russia|Middle East|Africa|Latin America|Canada|Mexico|Global South",
    },
    "Technology": {
        "Artificial intelligence": "Machine learning/ML|Generative AI/GenAI|AI safety|Open models/open weights|Model evaluation|Automation|AI governance|Training data|Robotics|Deepfakes|Compute capacity",
        "Hardware": "Semiconductors/chips/microchips|Lithography|Data centers|Batteries|Critical minerals|Electric vehicles/EVs|Telecommunications|Manufacturing",
        "Digital society": "Privacy/data protection|Internet access|Social media|Misinformation|Open source|Digital identity|Surveillance|Algorithms|Platforms|Accessibility",
    },
    "Science": {
        "Research": "Basic research|Research funding|Scientific integrity|Open data|Measurement|Uncertainty|Peer review|Space exploration|Satellites",
        "Climate & energy": "Climate change/global warming|Carbon emissions|Clean energy|Nuclear power|Fossil fuels|Solar energy|Electric grid|Extreme weather|Energy demand|Energy efficiency",
        "Health": "Public health|Health care/healthcare|Vaccines|Pandemics|Medicine|Clinical trials|Mental health|Nutrition",
    },
    "History": {
        "Periods": "Industrial Revolution|Great Depression|Cold War|World War II/WWII|Postwar reconstruction|Global financial crisis/2008 crisis|COVID-19/Covid pandemic|Great Inflation",
        "Historical forces": "Colonialism|Industrialization|Urbanization|Demographic change|Migration|Globalization|Economic integration|Technological change",
    },
    "Institutions": {
        "International bodies": "United Nations/UN|World Trade Organization/WTO|International Monetary Fund/IMF|World Bank|European Union/EU|NATO|ASEAN|G20|G7",
        "Public bodies": "Federal Reserve/Fed/FOMC|US Treasury/Treasury Department|Congress|White House|NIST|European Central Bank/ECB|Bank of Japan/BOJ|NASA",
        "Civil society": "Universities|Trade unions|Nonprofits|Journalism|Civil rights|Public trust|Media literacy",
    },
    "Public policy": {
        "Industrial policy": "Domestic production|Reshoring|Friend-shoring/friendshoring|CHIPS Act|Overcapacity|Procurement|Technology transfer|Infrastructure|Competition policy/antitrust",
        "Social policy": "Public funding|Education|Inequality|Skills training|Worker protections|Housing|Consumer protection|Discrimination|Civil liberties|Jobs/employment",
        "Government": "Regulation|Deregulation|Fiscal policy|Taxation|Public spending|Accountability|Transparency|Technical standards|Risk management|Audits|Elections",
    },
}
CROSS = {
    "Semiconductors": ("depends on", "Supply chains|Critical minerals|Lithography"),
    "Artificial intelligence": ("touches", "Jobs|Energy demand|Privacy|Civil rights|Productivity"),
    "Tariffs": ("affects", "Industrial policy|Inflation|Supply chains"),
    "Export controls": ("targets", "Semiconductors|National security"),
    "China": ("related", "Trade|South China Sea|Overcapacity"),
    "Health care": ("related", "Public funding|Public health"),
    "Interest rates": ("affects", "Credit|Inflation|Investment|Exchange rates"),
    "Federal Reserve": ("sets", "Monetary policy"),
    "AI safety": ("related", "Model evaluation|Risk management|Technical standards"),
    "Decoupling": ("contrast", "De-risking|Economic integration"),
    "Automation": ("affects", "Wages|Productivity|Skills training"),
}
RUBRIC = {"-2": "Explicit rejection", "-1": "Qualified opposition", "0": "Explicitly neutral or mixed",
          "1": "Qualified support", "2": "Unequivocal endorsement"}
ISSUES = [
    ("tpp", "Support US participation in the Trans-Pacific Partnership", "Trade", "The proposed TPP, not all regional or bilateral trade."),
    ("controls", "Narrow security restrictions to specific US–China risks", "Trade", "Targeted economic safeguards instead of broad restrictions."),
    ("navy", "Prioritize naval spending in Japan’s defense budget", "Security", "Relative allocation, not an increase in overall spending."),
    ("order", "Back the US AI Executive Order of October 2023", "Technology", "The order as a package. Repeal alone does not answer specific reporting or testing questions."),
    ("wait", "Wait for additional data before the next rate change", "Economics", "Only the speaker’s then-current recommendation to defer the next move."),
    ("tariffs", "Raise US tariffs on Chinese imports", "Trade", "New or higher duties, including targeted sectors. Distinguish a targeted measure from blanket coverage."),
    ("separation", "Seek broad US–China economic separation", "Trade", "Economy-wide decoupling. Restrictions on a single industry do not answer this question."),
    ("industry", "Use public investment to expand domestic manufacturing", "Trade", "Direct subsidies or public investment in industrial capacity."),
    ("trade", "Expand Pacific market access through trade agreements", "Trade", "Agreements reducing barriers across the Pacific."),
    ("rules", "Require AI developers to submit safety information to government", "Technology", "Mandatory reporting, distinct from voluntary disclosure or general support for safety."),
    ("testing", "Use pre-deployment safety testing for AI", "Technology", "Testing before release, whether voluntary or mandatory."),
    ("ai-use", "Expand government use of AI", "Technology", "Adoption by public agencies, not generic support for innovation."),
    ("rates", "Raise the federal funds target at the referenced meeting", "Economics", "The specified meeting only. Holding steady is opposition to a rise only when explicitly contrasted."),
    ("tight", "Maintain restrictive US monetary policy for longer", "Economics", "Continuing restraint in the period under discussion."),
    ("target", "Retain a 2% longer-run US inflation target", "Economics", "The numerical objective, not just price stability."),
    ("care", "Expand public funding for health care", "Public policy", "Require explicit mention of increased public financing. Praise for medicine is insufficient."),
]


def norm(s):
    return " ".join(unicodedata.normalize("NFKC", s).strip().casefold().split())


def slug(s):
    return re.sub(r"[^\w]+", "-", norm(s)).strip("-")


def issue_add(db, obj):
    from .intake import date
    key = obj["id"]
    check(re.fullmatch(r"[\w-]{1,60}", key), "Use a short stable issue ID")
    version = (one(db, "SELECT max(version) FROM issue WHERE id=?", key) or 0) + 1
    check(obj.get("version", version) == version, f"Next rubric version must be {version}")
    labels = obj.get("rubric", RUBRIC)
    check(set(labels) == set(RUBRIC) and all(isinstance(v, str) and v.strip() for v in labels.values()),
          "Provide a label at each point from -2 to +2")
    check(all(obj[k].strip() for k in ["proposition", "domain", "scope"]), "Describe the question, domain and scope")
    start, end = date(obj.get("valid_from")), date(obj.get("valid_to"))
    check(not start or not end or start <= end, "Reversed validity range")
    db.execute("INSERT INTO issue VALUES(?,?,?,?,?,?,?,?,?)",
               (key, version, obj["proposition"], obj["domain"], obj["scope"], dump(labels),
                dump(obj.get("aliases", [])), start, end))
    return {"id": key, "version": version}


def add_tag(db, name, parent=None, kind="topic", definition=None, aliases=()):
    tid = slug(name)
    check(tid, "Empty tag")
    db.execute("INSERT INTO tag VALUES(?,?,?,?,?,NULL)", (tid, name, kind, definition or name, parent))
    for term in set(map(norm, [name, tid, *aliases])):
        db.execute("INSERT INTO alias VALUES(?,?)", (term, tid))
    return tid


def populate(db):
    for domain, branches in TREE.items():
        root = add_tag(db, domain, kind="domain", definition="Research domain for " + ", ".join(branches))
        for label, terms in branches.items():
            aliases = ["AI"] if label == "Artificial intelligence" else []
            parent = add_tag(db, label, root, "family", f"{domain} · {label} and its specific topics", aliases)
            for item in terms.split("|"):
                name, *aliases = item.split("/")
                kind = {"Asia Pacific": "place", "Other regions": "place", "Periods": "period",
                        "International bodies": "organization", "Public bodies": "organization"}.get(label, "topic")
                add_tag(db, name, parent, kind, f"{name} in the context of {label.lower()} ({domain})", aliases)
    for name, (kind, related) in CROSS.items():
        for other in related.split("|"):
            db.execute("INSERT INTO relation VALUES(?,?,?)", (slug(name), kind, slug(other)))
    for key, prop, domain, scope in ISSUES:
        issue_add(db, dict(id=key, proposition=prop, domain=domain, scope=scope))


def terms(value):
    if isinstance(value, str):
        value = re.split("[,;]", value)
    check(isinstance(value, list) and all(isinstance(x, str) and len(x) <= 120 for x in value),
          "Tags must be short strings")
    return list(dict.fromkeys(t.strip() for t in value if t.strip()))


def classify(db, scope, target, tags):
    missing = []
    for raw in terms(tags):
        key = norm(raw)
        tag = one(db, "SELECT tag FROM alias WHERE term=?", key)
        if not tag:
            db.execute("INSERT OR IGNORE INTO candidate VALUES(?,?,?)", (key, raw, now()))
            missing.append(raw)
        db.execute("INSERT OR IGNORE INTO classification VALUES(?,?,?,?)", (scope, target, raw, tag))
    return missing


def vocabulary(db):
    tags = {r["id"]: {**r, "aliases": [], "related": []} for r in rows(db, "SELECT * FROM tag WHERE redirect IS NULL ORDER BY label")}
    for alias, tid in db.execute("SELECT term,tag FROM alias ORDER BY term"):
        if alias not in (tid, norm(tags[tid]["label"])):
            tags[tid]["aliases"].append(alias)
    for a, kind, b in db.execute("SELECT * FROM relation"):
        if a in tags and b in tags:
            tags[a]["related"].append([kind, b])
            tags[b]["related"].append(["related", a])
    return list(tags.values())


def tag_edit(db, obj):
    key = obj["id"]
    parent = obj.get("parent") or None
    if obj.get("approve"):
        check(one(db, "SELECT term FROM candidate WHERE term=?", key), "No such proposal")
        check(obj.get("target") or (obj["definition"].strip() and
              (parent is None or one(db,"SELECT id FROM tag WHERE id=? AND redirect IS NULL",parent))),
              "Describe the proposed topic and select a valid parent")
        target = obj.get("target") or add_tag(db, obj["label"], parent, "topic", obj["definition"])
        check(one(db, "SELECT id FROM tag WHERE id=? AND redirect IS NULL", target), "Unknown tag")
        db.execute("INSERT OR IGNORE INTO alias VALUES(?,?)", (key, target))
        check(one(db, "SELECT tag FROM alias WHERE term=?", key) == target, "Conflicting alias")
        for c in rows(db, "SELECT rowid,raw FROM classification WHERE tag IS NULL"):
            tid = one(db, "SELECT tag FROM alias WHERE term=?", norm(c["raw"]))
            if tid:
                db.execute("UPDATE classification SET tag=? WHERE rowid=?", (tid, c["rowid"]))
                db.execute("DELETE FROM candidate WHERE term=?", (norm(c["raw"]),))
        db.execute("DELETE FROM candidate WHERE term=?", (key,))
    elif obj.get("target"):
        target = obj["target"]
        check(all(one(db, "SELECT id FROM tag WHERE id=? AND redirect IS NULL", t) for t in [key,target]), "Unknown tag")
        check(not one(db, """WITH RECURSIVE tree(id) AS (VALUES(?) UNION SELECT tag.id FROM tag JOIN tree ON tag.parent=tree.id)
                       SELECT id FROM tree WHERE id=?""", key, target), "Cannot merge into itself or a descendant")
        for table in ["classification", "alias"]:
            db.execute(f"UPDATE {table} SET tag=? WHERE tag=?", (target, key))
        db.execute("UPDATE tag SET parent=? WHERE parent=?", (target, key))
        db.execute("UPDATE tag SET redirect=? WHERE id=? OR redirect=?", (target, key, key))
        for col in ["a", "b"]:
            db.execute(f"UPDATE OR IGNORE relation SET {col}=? WHERE {col}=?", (target, key))
        db.execute("DELETE FROM relation WHERE a=b OR a=? OR b=?", (key, key))
    else:
        check(obj["definition"].strip(), "Describe the tag")
        check(db.execute("UPDATE tag SET definition=? WHERE id=? AND redirect IS NULL",
                         (obj["definition"], key)).rowcount, "Unknown tag")
        for alias in terms(obj.get("aliases", [])):
            db.execute("INSERT INTO alias VALUES(?,?)", (norm(alias), key))
    db.execute("INSERT INTO review_log VALUES(?,?,?,?,?)", (uid("log"), "tag", key, now(), dump(obj)))
    return {"updated": key}
