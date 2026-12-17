from pathlib import Path
import re
import unicodedata
import json
from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, RDFS
from pymongo import MongoClient


HEO = Namespace("https://mathhub.info/heo#")


graphs = {
    "institution": Graph(),
    "program": Graph(),
    "po": Graph(),
    "examRegulation": Graph(),
    "courseOfStudy": Graph(),
    "module": Graph(),
    "degree": Graph(),
    "moduleAccount": Graph(),
    "moduleManual": Graph(),
    "moduleInRegulation": Graph(),
    "subject": Graph(),
    "specialisation": Graph(),
    "minor": Graph(),
    "person": Graph(),
    "roleAssignment": Graph(),
    "role": Graph(),
    "organization": Graph(),
    "courseSpec": Graph(),
    "courseOffering": Graph(),
}  

for graph in graphs.values():
    graph.bind("heo", HEO)

# graph_institution = Graph()
# graph_institution.bind("heo", HEO)

# graph_program = Graph()
# graph_program.bind("heo", HEO)

# graph_po = Graph()
# graph_po.bind("heo", HEO)

# graph_module = Graph()
# graph_module.bind("heo", HEO)

# graph_moduleManual = Graph()
# graph_moduleManual.bind("heo", HEO)

# graph_moduleInRegulation = Graph()
# graph_moduleInRegulation.bind("heo", HEO)

# graph_specialisation = Graph()
# graph_specialisation.bind("heo", HEO)

# graph_minor = Graph()
# graph_minor.bind("heo", HEO)

# graph_person = Graph()
# graph_person.bind("heo", HEO)

# graph_professor = Graph()
# graph_professor.bind("heo", HEO)
