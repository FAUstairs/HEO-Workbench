from pathlib import Path
import re
import unicodedata
import json
from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, RDFS
from pymongo import MongoClient

from utils.graph import graphs, HEO
from utils.utils import slugify


def readDipPersonData(address: str) -> Graph:
    graph = Graph()
    graph.parse("data/ttl/opendir_person.ttl", format="turtle")

    client = MongoClient(address)

    db = client["dip"]
    collection = db["planned_events"]

    for document in collection.find():
        for course in document["courses"]:
            for person in course["responsible"]:
                subject_person = next(
                    (
                        s for s in graph.subjects(HEO.hasFirstName, Literal(person.get("firstname")))
                        if (s, HEO.hasLastName, Literal(person.get("surname"))) in graph
                    ),
                    None
                )
                if subject_person is None:
                    subject_person = HEO["person-" + slugify(person.get("firstname") + "_" + person.get("surname"))]
                else:
                    graph.add((subject_person, RDF.type, HEO.Person))
                    graph.add((subject_person, HEO["hasFirstName"], Literal(person.get("firstname"))))
                    graph.add((subject_person, HEO["hasLastName"], Literal(person.get("surname"))))
                graph.add((subject_person, HEO["idm"], Literal(person.get("idm_uid"))))

    graph.serialize(destination="data/ttl/opendir_person.ttl", format="turtle")


def readDipCourseData(address: str) -> Graph:
    graph = Graph()
    graph.parse("data/ttl/opendir_person.ttl", format="turtle")

    client = MongoClient(address)

    db = client["dip"]
    collection = db["planned_events"]

    for document in collection.find():
        subject_courseSpec = HEO["coursespec-" + slugify(document.get("title"))]
        graphs["courseSpec"].add((subject_courseSpec, RDF.type, HEO.CourseSpec))
        graphs["courseSpec"].add((subject_courseSpec, HEO["courseTitle"], Literal(document.get("title"))))
        graphs["courseSpec"].add((subject_courseSpec, HEO["courseType"], Literal(document.get("eventtype"))))


        for person in document["responsible"]:
            subject_person = next(
                (
                    s for s in graph.subjects(HEO.idm, Literal(person.get("idm_uid")))
                ),
                None
            )

            if subject_person is not None:
                graphs["courseSpec"].add((subject_courseSpec, HEO["hasResponsiblePerson"], subject_person))




        # for course in document["courses"]:

        #     # TEMP
        #     graphs["courseSpec"].add((subject_courseSpec, HEO["eventID"], Literal(document.get("event_id"))))

        #     for subject_module in subjects_module:
        #         graphs["courseSpec"].add((subject_courseSpec, HEO["partOfModule"], subject_module))

        #     # search for person in person graph in order to link with the courseSpec
        #     responsible_persons = course.get("responsible", [])
        #     for person in responsible_persons:
        #         subject_person = None

        #         for s in graphs["person"].subjects(HEO.hasFirstName, Literal(person.get("firstname"))):
        #             if Literal(person.get("surname")) in graphs["person"].objects(s, HEO.hasLastName):
        #                 subject_person = s
        #                 break

        #         if subject_person is None:
        #             subject_person = HEO["person-" + slugify(person.get("firstname") + "_" + person.get("surname"))]
        #             graphs["person"].add((subject_person, RDF.type, HEO.Person))
        #             graphs["person"].add((subject_person, HEO["hasFirstName"], Literal(person.get("firstname"))))
        #             graphs["person"].add((subject_person, HEO["hasLastName"], Literal(person.get("surname"))))
        #         graphs["courseSpec"].add((subject_courseSpec, HEO["hasResponsiblePerson"], subject_person))
        #         graphs["person"].add((subject_person, HEO["idm"], Literal(person.get("idm_uid"))))

        #     # create courseOffering instances for each courseSpec
        #     subject_courseOffering = HEO["courseoffering-" + slugify(course.get("title"))]
        #     graphs["courseOffering"].add((subject_courseOffering, RDF.type, HEO.CourseOffering))
        #     for planned_date in course.get("planned_dates", []):
        #         graphs["courseOffering"].add((subject_courseOffering, HEO.rhythm, Literal(planned_date.get("rhythm"))))
        #         graphs["courseOffering"].add((subject_courseOffering, HEO.startDate, Literal(planned_date.get("combined_start"))))
        #         graphs["courseOffering"].add((subject_courseOffering, HEO.endDate, Literal(planned_date.get("combined_end"))))
        #         graphs["courseOffering"].add((subject_courseOffering, HEO.offeringOf, subject_courseSpec))

        #         # Create Instructor for each courseOffering
        #         for instructor in planned_date.get("instructors", []):
        #             subject_instructor = HEO["person-" + slugify(instructor.get("firstname") + "_" + instructor.get("surname"))]
        #             graphs["person"].add((subject_instructor, RDF.type, HEO.Instructor))
        #             graphs["person"].add((subject_instructor, HEO["hasFirstName"], Literal(instructor.get("firstname"))))
        #             graphs["person"].add((subject_instructor, HEO["hasLastName"], Literal(instructor.get("surname"))))
        #             graphs["person"].add((subject_instructor, HEO["idm"], Literal(instructor.get("idm_uid"))))
        #             graphs["person"].add((subject_instructor, HEO["holdsCourse"], subject_courseOffering))

    graphs["courseSpec"].serialize(destination="data/ttl/dip_courseSpec.ttl", format="turtle")
    # graphs["courseOffering"].serialize(destination="data/ttl/dip_courseOffering.ttl", format="turtle")


def readDipData(address: str) -> Graph:

    readDipPersonData(address)

    readDipCourseData(address)
