import re
from pathlib import Path
from rdflib import Graph, Namespace, RDF

NS = Namespace("http://example.org/counsel#")
g = Graph().parse(Path(__file__).parent.parent / "ontology" / "counselling.ttl")

def name(node):
    return str(node).split("#")[-1]

def analyse(question):
    """Find concerns, then follow ontology links to documents and referrals."""
    q = question.lower()
    found = {s for s, kw in g.subject_objects(NS.keyword)
             if re.search(r"\b" + re.escape(str(kw)), q)}
    # Record hasConcern for this anonymous student (memory only, never saved)
    session = Graph()
    session.add((NS.CurrentStudent, RDF.type, NS.Student))
    for concern in found:
        session.add((NS.CurrentStudent, NS.hasConcern, concern))
    found = set(session.objects(NS.CurrentStudent, NS.hasConcern))
    docs, services = set(), set()
    facts = [f"CurrentStudent hasConcern {name(c)}" for c in found]
    for c in found:
        related = set(g.objects(c, NS.relatedTo)) | set(g.subjects(NS.relatedTo, c))
        for concern in {c} | related:
            docs |= {str(g.value(d, NS.fileName)) for d in g.objects(concern, NS.recommendsResource)}
        for rel in (NS.supportedBy, NS.requiresReferral):
            for s in g.objects(c, rel):
                text = f"{g.value(s, NS.title)} ({g.value(s, NS.contact)})"
                services.add(text)
                facts.append(f"{name(c)} {name(rel)} {text}")
    return {"concerns": sorted(map(name, found)), "files": sorted(docs),
            "services": sorted(services), "facts": sorted(facts)}
