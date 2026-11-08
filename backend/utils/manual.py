from pathlib import Path
import re
import unicodedata
import json
from utils.fauapiWriter import readOpendirData
from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, RDFS
from pymongo import MongoClient

from utils.dipReader import readDipData
from utils.utils import slugify
from utils.graph import graphs, HEO
from urllib.parse import urlparse, parse_qs


def connectDomainmodel(raw: str) -> Graph:
    graph_competency = Graph()

    graph_desc = Graph()
    graph_defs = Graph()
    ttl_dir = Path(raw + "/modules")
    ttl_dir_defs = Path(raw + "/defs")
    ttl_dir_all = [
        Path("/home/potechius/MathHub/smglom"),
        Path("/home/potechius/MathHub/smglom"),
        Path("/home/potechius/MathHub/courses/FAU/IWGS")
    ]

    # Read module descriptions from .ttl files in the specified directory and its subdirectories
    for ttl_file in sorted(ttl_dir.rglob("*.ttl")):
        graph_desc.parse(ttl_file, format="turtle")
    for ttl_file in sorted(ttl_dir_defs.rglob("*.ttl")):
        graph_defs.parse(ttl_file, format="turtle")

    for ttl_dir in ttl_dir_all:
        for ttl_file in sorted(ttl_dir.rglob("*.ttl")):
            graph_defs.parse(ttl_file, format="turtle")

    # read module graph
    graph_module = Graph()
    graph_module.parse("data/ttl/edu_module.ttl", format="turtle")


    ULO = Namespace("http://mathhub.info/ulo#")
    DC = Namespace("http://purl.org/dc/terms#")

    subjects = list(graph_desc.subjects(RDF.type, ULO.document))
    for subject in subjects:
        print(f"Subject: {subject}")
        module_id = parse_qs(urlparse(subject).query)["d"][0]
        print(f"Module ID: {module_id}")  # 107372

        # get all concepts related to the module_id from the module graph
        objects = list(graph_desc.objects(subject, DC.requires))
        for obj in objects:
            subjects_concept = [
                subject_concept
                for subject_concept in graph_defs.subjects(RDF.type, ULO.declaration)
                if str(obj) in str(subject_concept)
            ]

            if not subjects_concept:
                print(f"No concept found for object: {obj}")
                continue

            # get the concept name
            concept_name = parse_qs(urlparse(str(subjects_concept[0])).query)["s"][0]


            # get the module instance from the module graph using the module_id
            subject_module = next(
                (
                    s for s in graph_module.subjects(HEO["moduleID"], Literal(int(module_id)))
                ),
                None,
            )

            if not subject_module:
                print(f"No module instance found for module ID: {module_id}")
                continue

            subject_competency = HEO["competency-" + slugify(concept_name)]
            graph_competency.add((subject_competency, RDF.type, HEO.Competency))
            graph_competency.add((subject_competency, HEO["competencyLabel"], Literal(concept_name)))
            graph_competency.add((subject_competency, HEO["resourceURI"], Literal(str(subjects_concept[0]))))

            graph_module.add((subject_module, HEO["teachingPromise"], subject_competency))

            print(f"Concept Name: {concept_name}")

        # break

    graph_competency.serialize(destination="data/ttl/manual_competency.ttl", format="turtle")

    graph_module.serialize(destination="data/ttl/edu_module.ttl", format="turtle")

    return None
