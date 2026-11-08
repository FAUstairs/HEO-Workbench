from pathlib import Path
import re
import unicodedata
import json
from utils.fauapiWriter import readOpendirData
from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, RDFS
from pymongo import MongoClient

from utils.dipReader import readDipData
from utils.campoReader import readCampoData
from utils.manual import connectDomainmodel
from utils.utils import slugify
from utils.graph import graphs, HEO







def main() -> None:
    readOpendirData(None)

    # pathDip = "mongodb://localhost:27017"
    # graphDip = readDipData(pathDip)
    # print("DIP data read and RDF graphs created successfully.")

    # readCampoData(None)

    # connectDomainmodel("/home/potechius/MathHub/courses/FAU/module-descriptions/.flams")


if __name__ == "__main__":
    main()