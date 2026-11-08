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


def parsePerson(raw: str) -> dict:
    raw = raw.strip()

    name_part, _, role_part = raw.partition(" (")
    role = role_part.rstrip(")") if role_part else ""

    title_match = re.match(
        r"^(?P<title>(?:Prof\.\s*)?(?:Dr\.-Ing\.|Dr\.|PD\s+Dr\.-Ing\.|PD\s+Dr\.)\s+)?(?P<rest>.+)$",
        name_part
    )

    if title_match:
        title = (title_match.group("title") or "").strip()
        rest = title_match.group("rest").strip()
    else:
        title = ""
        rest = name_part

    parts = rest.split()

    if len(parts) == 0:
        firstname = ""
        lastname = ""
    elif len(parts) == 1:
        firstname = ""
        lastname = parts[0]
    else:
        firstname = " ".join(parts[:-1])
        lastname = parts[-1]

    return {
        "title": title,
        "firstname": firstname,
        "lastname": lastname,
        "role": role.removeprefix("Zuständigkeit: "),
        "slug": slugify(f"{firstname}_{lastname}") if lastname else slugify(rest),
    }



def createPersonInstance(person_str: str, module_subject: URIRef, graph_module: Graph, graph_person: Graph) -> None:
    person_data = parsePerson(person_str)



    subject_person = next(
        (
            s for s in graph_person.subjects(HEO.hasFirstName, Literal(person_data["firstname"]))
            if (s, HEO.hasLastName, Literal(person_data["lastname"])) in graph_person
        ),
        None
    )

    if subject_person is None:
        return

    # if "Prof." in person_data["title"]:
    #     # print("YUO")
    #     # graph_current = graphs["professor"]
    #     graph_current = graphs["person"]
    #     subject_person = HEO["person-" + person_data["slug"]]
    #     graph_current.add((subject_person, RDF.type, HEO.Professor))
    # else:
    #     graph_current = graphs["person"]
    #     subject_person = HEO["person-" + person_data["slug"]]
    #     graph_current.add((subject_person, RDF.type, HEO.Person))

    # Add academic title only if it exists
    # if person_data["title"]:
    #     graph_current.add((subject_person, HEO["academicTitle"], Literal(person_data["title"])))
    # graph_current.add((subject_person, HEO["hasFirstName"], Literal(person_data["firstname"])))
    # graph_current.add((subject_person, HEO["hasLastName"], Literal(person_data["lastname"])))
    # graph_current.add((subject_person, HEO["role"], Literal(person_data["role"])))

    # Link the person to the module
    if person_data["role"] == "Verantwortliche/-r":
        graph_module.add((module_subject, HEO["coordinatedBy"], subject_person))
    elif person_data["role"] == "Bearbeiter/-in":
        graph_module.add((module_subject, HEO["maintainedBy"], subject_person))
    return None




def readCampoDataProgram(path: Path) -> Graph:
    graph_module = Graph()
    graph_module.parse("data/ttl/edu_module.ttl", format="turtle")

    graph_person = Graph()
    graph_person.parse("data/ttl/opendir_person.ttl", format="turtle")

    # Iterate through the institution folders
    for entry in path.iterdir():
        if entry.is_dir():
            folder_name_institution = entry.name
            # safe_name_institution = slugify(folder_name_institution)
            # subject_institution = HEO["institution-" + safe_name_institution]

            # # Add each folder as a institution in the RDF graph
            # graphs["institution"].add((subject_institution, RDF.type, HEO.Institution))
            # graphs["institution"].add((subject_institution, RDFS.label, Literal(folder_name_institution)))
            # graphs["institution"].add((subject_institution, HEO["institutionType"], Literal("Faculty")))

            # Iterate through the program folders
            for subentry in entry.iterdir():
                if subentry.is_dir():
                    folder_name_program = subentry.name
                    # safe_name_program = slugify(folder_name_program)
                    # subject_program = HEO["program-" + safe_name_program]

                    # # Add each program folder as a program in the RDF graph
                    # graphs["program"].add((subject_program, RDF.type, HEO.Program))
                    # graphs["program"].add((subject_program, RDFS.label, Literal(folder_name_program)))
                    # graphs["program"].add((subject_program, HEO["programTitle"], Literal(folder_name_program)))


                    # # Link the program to its institution
                    # graphs["institution"].add((subject_institution, HEO["hosts"], subject_program))

                    # Iterate through the json files (examination regulation) in the program folder
                    for json_file in subentry.glob("*.json"):
                        with json_file.open("r", encoding="utf-8") as f:
                            data = json.load(f)
                            # subject_po = HEO["po-" + slugify(data["label"])]
                            # graphs["po"].add((subject_po, RDF.type, HEO.ExaminationRegulation))
                            # graphs["po"].add((subject_po, RDFS.label, Literal(data["label"])))
                            # graphs["po"].add((subject_po, HEO["regulationTitle"], Literal(data["label"])))
                            # graphs["po"].add((subject_po, HEO["regulationIdentifier"], Literal(data["label"].rsplit(" ", 1)[-1])))

                            # Add each program folder as a ModuleManual
                            # subject_manual = HEO["modulemanual-" + slugify(data["label"])]
                            # graphs["moduleManual"].add((subject_manual, RDF.type, HEO.ModuleManual))
                            # graphs["moduleManual"].add((subject_manual, HEO["manualTitle"], Literal(data["label"])))
                            # # Link the examination regulation to its program
                            # graphs["po"].add((subject_po, HEO["definesProgram"], subject_program))

                            # # Link the ModuleManual to its examination regulation
                            # graphs["po"].add((subject_po, HEO["moduleManual"], subject_manual))


                            # Iterate over each module in the examination regulation and create a ModuleInRegulation and Module instance. Create the Module only if it does not exist yet.
                            for module in data.get("modules", []):
                                # print(module["elementnr"])
                                subject_module = next(
                                    (
                                        s for s in graph_module.subjects(HEO.moduleCode, Literal(int(module["elementnr"])))
                                    ),
                                    None
                                )

                                if subject_module is None:
                                    # print(f"Creating new module instance for module code: {module['elementnr']}")
                                    continue

                                # TEMP: should be in moduleInRegulation graph, but for now in module graph
                                graph_module.add((subject_module, HEO["moduleID"], Literal(int(module["moduleId"]))))

                                # else:
                                #     # pass
                                #     print(f"Module instance already exists for module code: {module['elementnr']}")


                                # subject_moduleInRegulation = HEO["moduleInRegulation-" + slugify(module["moduleId"] + "_" + slugify(module["title"]))]
                                # graphs["moduleInRegulation"].add((subject_moduleInRegulation, RDF.type, HEO.ModuleInRegulation))
                                # graphs["moduleInRegulation"].add((subject_moduleInRegulation, HEO["moduleID"], Literal(module["moduleId"])))

                                # # Link the ModuleInRegulation to its ModuleManual
                                # graphs["moduleManual"].add((subject_manual, HEO["describesModule"], subject_moduleInRegulation))

                                # subject_module = HEO["module-" + slugify(module["title"])]
                                # graphs["module"].add((subject_module, RDF.type, HEO.Module))
                                # graphs["module"].add((subject_module, RDFS.label, Literal(module["title"])))
                                # graphs["module"].add((subject_module,  HEO["moduleTitle"], Literal(module["title"])))
                                # graphs["module"].add((subject_module, HEO["moduleCode"], Literal(module["elementnr"])))

                                # # TEMP
                                # graphs["moduleInRegulation"].add((subject_moduleInRegulation, HEO["moduleCode"], Literal(module["elementnr"])))



                                # category = module.get("category", "Unknown")
                                # module_type = category.split(" ")[0]
                                # module_type_name = category.split(" ", 1)[1] if len(category.split(" ")) > 1 else "Unknown"
                                # if module_type == "VR":
                                #     subject_specialisation = HEO["specialisation-" + slugify(module_type_name)]
                                #     # Add specialisation instance
                                #     graphs["specialisation"].add((subject_specialisation, RDF.type, HEO.Specialisation))
                                #     graphs["specialisation"].add((subject_specialisation, HEO["specialisationName"], Literal(module_type_name)))
                                #     # Link the specialisation to the examination regulation
                                #     graphs["specialisation"].add((subject_specialisation, HEO["specialisationDefinedBy"], subject_po))
                                #     # Link the moduleInRegulation to the specialisation
                                #     graphs["moduleInRegulation"].add((subject_moduleInRegulation, HEO["isSpecialisation"], subject_specialisation))
                                #     graphs["moduleInRegulation"].add((subject_moduleInRegulation, HEO["moduleType"], Literal("Vertiefungsrichtung")))
                                # elif module_type == "NF":
                                #     subject_minor = HEO["minor-" + slugify(module_type_name)]
                                #     # Add minor instance
                                #     graphs["minor"].add((subject_minor, RDF.type, HEO.Minor))
                                #     graphs["minor"].add((subject_minor, HEO["minorName"], Literal(module_type_name)))
                                #     # Link the minor to the examination regulation
                                #     graphs["minor"].add((subject_minor, HEO["minorDefinedBy"], subject_po))
                                #     # Link the moduleInRegulation to the minor
                                #     graphs["moduleInRegulation"].add((subject_moduleInRegulation, HEO["isMinor"], subject_minor))
                                #     graphs["moduleInRegulation"].add((subject_moduleInRegulation, HEO["moduleType"], Literal("Nebenfach")))
                                # elif module_type == "Praktikum":
                                #     graphs["moduleInRegulation"].add((subject_moduleInRegulation, HEO["moduleType"], Literal("Praktikum")))
                                # elif module_type == "Hauptseminar":
                                #     graphs["moduleInRegulation"].add((subject_moduleInRegulation, HEO["moduleType"], Literal("Hauptseminar")))
                                # elif module_type == "Gesamtkonto":
                                #     graphs["moduleInRegulation"].add((subject_moduleInRegulation, HEO["moduleType"], Literal("Pflichtmodul")))
                                # else:
                                #     graphs["moduleInRegulation"].add((subject_moduleInRegulation, HEO["moduleType"], Literal("Unknown")))

                                # # Link the ModuleInRegulation to its Module
                                # graphs["moduleInRegulation"].add((subject_moduleInRegulation, HEO["basedOnModule"], subject_module))

                                # Update module instance based in <moduleID>.json file
                                modulePath = Path("data/campo/modules") / f"{folder_name_institution}/{folder_name_program}/{module['moduleId']}.json"
                                #print(f"Checking for module file: {modulePath}")
                                if modulePath.exists():
                                    with modulePath.open("r", encoding="utf-8") as mf:
                                        module_data = json.load(mf)
                                        module_metadata = module_data.get("metadata", {})
                                        module_description = module_data.get("descriptionSections", {})

                                        # Add person instances and link them to the module
                                        coordinator = module_metadata.get("Verantwortliche/r", "")
                                        if isinstance(coordinator, list):
                                            for person in coordinator:
                                                createPersonInstance(person, subject_module, graph_module, graph_person)
                                        else:
                                            createPersonInstance(coordinator, subject_module, graph_module, graph_person)




                                        # graphs["module"].add((subject_module, HEO["durationTerms"], Literal(module_description.get("Dauer des Moduls", ""))))
                                        # # graph_module.add((subject_module, HEO["moduleDescription"], Literal(module_description.get("Inhalt", ""))))
                                        # graphs["module"].add((subject_module, HEO["offeringFrequency"], Literal(module_description.get("Angebotshäufigkeit", ""))))                                    

                                        # # TEMP ?
                                        # graphs["module"].add((subject_module, HEO["unitID"], Literal(module_data["lehrveranstaltungen"][0]["unitId"])))


                                        # graphs["moduleInRegulation"].add((subject_moduleInRegulation, HEO["contactHours"], Literal(module_description.get("Präsenzzeit", ""))))
                                        # graphs["moduleInRegulation"].add((subject_moduleInRegulation, HEO["languageOfInstructions"], Literal(module_metadata.get("Unterrichts- und Prüfungssprache", ""))))
                                        # graphs["moduleInRegulation"].add((subject_moduleInRegulation, HEO["selfStudyHours"], Literal(module_description.get("Eigenstudium", ""))))
                                        # graphs["moduleInRegulation"].add((subject_moduleInRegulation, HEO["recommendedStudyTerm"], Literal(module_metadata.get("Empfohlenes FS", ""))))



    graph_module.serialize(destination="data/ttl/edu_module.ttl", format="turtle")
    return None

def readCampoData(path: Path) -> None:
    readCampoDataProgram(Path("data/campo/programs"))
