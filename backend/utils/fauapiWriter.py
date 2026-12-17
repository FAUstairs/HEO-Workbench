from pathlib import Path
import re
import unicodedata
import json
from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, RDFS
from pymongo import MongoClient
import ijson
from uuid import uuid4
from decimal import Decimal

from utils.graph import graphs, HEO
from utils.utils import slugify, snake_to_pascal

def readPersonData():
    roles = [
        "deputy",
        "guestresearcher",
        "visitinglecturer",
        "faugra-gremiumbetreuung",
        "faugra-deputyhead",
        "faugra-mitgliederverwaltung",
        "assistentprofessor",
        "junior_professor",
        "technical_employee",
        "library_staff",
        "faugra-stellv_mitglied_aus_der_gruppe_der_studierenden",
        "scholarshipholder",
        "scientific_employee",
        "faugra-stellv_mitglied_aus_der_gruppe_der_wissenschafts_und_kunststuetzenden_mitarbeiterinnen_und_mitarbeiter",
        "custom_public",
        "leader",
        "faugra-stellv_mitglied_aus_der_gruppe_der_hauptberuflichen_hochschullehrerinnen_und_hochschullehrer",
        "doctoratecandidate_without_contract",
        "studentemployee",
        "secretary",
        "employee",
        "adjunct_professor",
        "guestlecturer",
        "faugra-advisorymember",
        "retired_professor",
        "faugra-head",
        "professor",
        "administrative_employee",
        "custom",
        "trainee",
        "honorary_professor",
        "other_scientific_employee",
        "faugra-stellv_mitglied_aus_der_gruppe_der_wissenschaftlichen_und_kuenstlerischen_mitarbeiterinnen_mitarbeiter_und_promovierenden",
        "faugra-member",
    ]

    with open('data/opendir/persons.json') as json_data:
        dat = json.load(json_data)["data"]

        for person in dat:
            subject_person = HEO["person-" + person["identifier"]]
            graphs["person"].add((subject_person, RDF.type, HEO.Person))

            graphs["person"].add((subject_person, HEO.hasFirstName, Literal(person["givenName"])))
            graphs["person"].add((subject_person, HEO.hasLastName, Literal(person["familyName"])))

            if person.get("personalTitle"):
                graphs["person"].add((subject_person, HEO.academicTitle, Literal(person["personalTitle"])))

            if person.get("personalTitleSuffix"):
                graphs["person"].add((subject_person, HEO.personalTitle, Literal(person["personalTitleSuffix"])))

            if person.get("email"):
                graphs["person"].add((subject_person, HEO.emailAddress, Literal(person["email"])))

            if person.get("telephone"):
                graphs["person"].add((subject_person, HEO.phone, Literal(person["telephone"])))

            if person.get("pronoun"):
                graphs["person"].add((subject_person, HEO.pronoun, Literal(person["pronoun"])))


            # create roleAssignment instances for each person
            for contact in person["contacts"]:
                subject_roleAssignment = HEO["roleAssignment-" + contact["identifier"]]
                graphs["person"].add((subject_person, HEO.hasRoleAssignment, subject_roleAssignment))
                if contact.get("mails"):
                    for mail in contact["mails"]:
                        graphs["roleAssignment"].add((subject_roleAssignment, HEO.roleEmailAddress, Literal(mail)))
                if contact.get("phones"):
                    for phone in contact["phones"]:
                        graphs["roleAssignment"].add((subject_roleAssignment, HEO.rolePhone, Literal(phone)))
                
                subject_organization = HEO["organization-" + contact["organization"]["identifier"]]
                graphs["roleAssignment"].add((subject_roleAssignment, HEO.atInstitution, subject_organization))
                graphs["roleAssignment"].add((subject_roleAssignment, HEO.roleType, Literal(contact["function"])))

                # check if a person is some kind of professor
                if contact["function"] in ["professor", "honorary_professor", "adjunct_professor", "assistant_professor", "junior_professor", "retired_professor"]:
                    graphs["roleAssignment"].add((subject_roleAssignment, RDF.type, HEO.Professor))
                else:
                    graphs["roleAssignment"].add((subject_roleAssignment, RDF.type, HEO.RoleAssignment))
                # graphs["roleAssignment"].add((subject_roleAssignment, RDF.type, HEO[snake_to_pascal(contact["function"])]))
                graphs["roleAssignment"].add((subject_roleAssignment, HEO.roleTitle, Literal(contact["functionLabel"]["de"], lang="de")))
                graphs["roleAssignment"].add((subject_roleAssignment, HEO.roleTitle, Literal(contact["functionLabel"]["en"], lang="en")))


    graphs["person"].serialize(destination="data/ttl/opendir_person.ttl", format="turtle")
    graphs["roleAssignment"].serialize(destination="data/ttl/opendir_roleAssignment.ttl", format="turtle")

def readOrganizationData():
    with open('data/opendir/organizations.json') as json_data:
        dat = json.load(json_data)["data"]

        for organization in dat:
            subject_organization = HEO["organization-" + organization["identifier"]]
            graphs["organization"].add((subject_organization, RDF.type, HEO.Institution))
            graphs["organization"].add((subject_organization, HEO.institutionName, Literal(organization["name"])))
            graphs["organization"].add((subject_organization, HEO.institutionDescription, Literal(organization["longDescription"]["de"], lang="de")))
            graphs["organization"].add((subject_organization, HEO.institutionDescription, Literal(organization["longDescription"]["en"], lang="en")))

            if organization.get("parentOrganization"):
                graphs["organization"].add((subject_organization, HEO.partOfInstitution, HEO["organization-" + organization["parentOrganization"]["identifier"]]))

            if organization.get("address"):
                if organization["address"].get("phone"):
                    graphs["organization"].add((subject_organization, HEO.institutionPhone, Literal(organization["address"]["phone"])))
                if organization["address"].get("mail"):
                    graphs["organization"].add((subject_organization, HEO.institutionEmail, Literal(organization["address"]["mail"])))
                if organization["address"].get("url"):
                    graphs["organization"].add((subject_organization, HEO.institutionWebsite, Literal(organization["address"]["url"])))
                if organization["address"].get("street"):
                    graphs["organization"].add((subject_organization, HEO.institutionStreet, Literal(organization["address"]["street"])))
                if organization["address"].get("zip"):
                    graphs["organization"].add((subject_organization, HEO.institutionZIP, Literal(organization["address"]["zip"])))
                if organization["address"].get("city"):
                    graphs["organization"].add((subject_organization, HEO.institutionCity, Literal(organization["address"]["city"])))
                if organization["address"].get("faumap"):
                    graphs["organization"].add((subject_organization, HEO.institutionMap, Literal(organization["address"]["faumap"])))

    graphs["organization"].serialize(destination="data/ttl/opendir_organization.ttl", format="turtle")


def readSubjectsData():
    with open('data/edu/subjects.json') as json_data:
        dat = json.load(json_data)["data"]

        for subject in dat:
            subject_subject = HEO["subject-" + subject["identifier"]]
            graphs["subject"].add((subject_subject, RDF.type, HEO.Subject))
            graphs["subject"].add((subject_subject, HEO.subjectName, Literal(subject["name"])))
            graphs["subject"].add((subject_subject, HEO.campoKey, Literal(subject["campo_key"])))

    graphs["subject"].serialize(destination="data/ttl/edu_subject.ttl", format="turtle")


def readCourseOfStudyData():
    subjectTypeDict = {
        "H": "Hauptfach",
        "E": "Erstfach",
        "Z": "Zweitfach",
        "D": "Didaktikfach"
    }
    studyModeDict = {
        "V": "Vollzeitstudium",
        "D": "Duales Studium",
        "T": "Teilzeitstudium",
    }
    enrollmentTypeDict = {
        "1": "reguläres Studium",
        "2": "Zweitstudium",
        "3": "Sonderfall",
        "4": "Erweiterungsprüfung / Zertifikat",
        "5": "Promotion",
        "6": "verschiedene Sonderfälle",
        "7": "insbesondere Master bzw. Austausch-Master",
        "8": "Notenverbesserung",
        "9": "Modul-/Zusatz-/Transition Studies u. Ä.",
    }


    # Read the subjects data first to connect a course of study to its subject
    graph = Graph()
    graph.parse("data/ttl/edu_subject.ttl", format="turtle")
    graph.parse("data/ttl/edu_degree.ttl", format="turtle")

    with open('data/edu/coursesOfStudy.json') as json_data:
        dat = json.load(json_data)["data"]

        for courseOfStudy in dat:
            subject_courseOfStudy = HEO["courseOfStudy-" + courseOfStudy["identifier"]]
            graphs["courseOfStudy"].add((subject_courseOfStudy, RDF.type, HEO.CourseOfStudy))
            graphs["courseOfStudy"].add((subject_courseOfStudy, HEO.programTitle, Literal(courseOfStudy["name"])))
            graphs["courseOfStudy"].add((subject_courseOfStudy, HEO.programCampoKey, Literal(courseOfStudy["campo_key"])))

            # Connect the course of study to its degree
            degree_campo_key = courseOfStudy.get("campo_key").split("|")[0]
            for subject in graph.subjects(HEO.degreeCampoKey, Literal(degree_campo_key)):
                graphs["courseOfStudy"].add((subject_courseOfStudy, HEO.credentialForProgram, subject))

            # Get subject campo key and search for the corresponding subject in the subjects graph
            subject_campo_key= courseOfStudy.get("campo_key").split("|")[1] 
            for subject in graph.subjects(HEO.campoKey, Literal(subject_campo_key)):
                graphs["courseOfStudy"].add((subject_courseOfStudy, HEO.teachesSubject, subject))

            enrollmentType = courseOfStudy.get("campo_key").split("|")[9] 
            graphs["courseOfStudy"].add((subject_courseOfStudy, HEO.enrollmentType, Literal(enrollmentTypeDict.get(enrollmentType, "Unknown"))))

            studyMode = courseOfStudy.get("campo_key").split("|")[8] 
            graphs["courseOfStudy"].add((subject_courseOfStudy, HEO.studyMode, Literal(studyModeDict.get(studyMode, "Unknown"))))

            subjectType = courseOfStudy.get("campo_key").split("|")[4] 
            graphs["courseOfStudy"].add((subject_courseOfStudy, HEO.subjectType, Literal(subjectTypeDict.get(subjectType, "Unknown"))))

    graphs["courseOfStudy"].serialize(destination="data/ttl/edu_courseOfStudy.ttl", format="turtle")



def readDegreeData():
    with open('data/edu/degrees.json') as json_data:
        dat = json.load(json_data)["data"]

        for degree in dat:
            subject_degree = HEO["degreeCertificate-" + degree["identifier"]]
            graphs["degree"].add((subject_degree, RDF.type, HEO.DegreeCertificate))
            graphs["degree"].add((subject_degree, HEO.certificateTitle, Literal(degree["name"])))
            graphs["degree"].add((subject_degree, HEO.degreeCampoKey, Literal(degree["campo_key"])))

    graphs["degree"].serialize(destination="data/ttl/edu_degree.ttl", format="turtle")


def readExamRegulationData():
    def processNodes(nodes, subject_examReg, parent_node):
        for moduleAccount in nodes:
            subject_moduleAccount = HEO["moduleAccount-" + moduleAccount["identifier"]]
            graphs["moduleAccount"].add((subject_moduleAccount, RDF.type, HEO.ModuleAccount))
            graphs["moduleAccount"].add((subject_moduleAccount, HEO.moduleAccountName, Literal(moduleAccount["node_name"])))
            graphs["moduleAccount"].add((subject_moduleAccount, HEO.isElective, Literal(moduleAccount["uw_elective"])))
            graphs["moduleAccount"].add((subject_moduleAccount, HEO.moduleAccountDefinedBy, subject_examReg))

            if parent_node:
                graphs["moduleAccount"].add((subject_moduleAccount, HEO.partOfModuleAccount, parent_node))

            bonus = moduleAccount.get("bonus")
            if bonus is None:
                bonus = 0
            graphs["moduleAccount"].add((subject_moduleAccount, HEO.contributeModuleAccountECTS, Literal(int(bonus))))

            # process modules for each node
            for module in moduleAccount["children"]["modules"]:
                # subject_module = HEO["module-" + slugify(module["module_name"]["de"])]
                subject_module = HEO["module-" + str(module["module_nr"]) + "-"+ slugify(module["module_name"]["de"])]
                graphs["module"].add((subject_module, RDF.type, HEO.Module))
                graphs["module"].add((subject_module, HEO.moduleName, Literal(module["module_name"]["de"], lang="de")))
                graphs["module"].add((subject_module, HEO.moduleName, Literal(module["module_name"]["en"], lang="en")))
                graphs["module"].add((subject_module, HEO.moduleCode, Literal(module["module_nr"])))


                subject_moduleInRegulation = HEO["moduleInRegulation-" + module["identifier"]]
                graphs["moduleInRegulation"].add((subject_moduleInRegulation, RDF.type, HEO.ModuleInRegulation))
                graphs["moduleInRegulation"].add((subject_moduleInRegulation, HEO.basedOnModule, subject_module))
                graphs["moduleInRegulation"].add((subject_moduleInRegulation, HEO.isInModuleAccount, subject_moduleAccount))
                
            # process nested nodes for each node
            processNodes(moduleAccount["children"]["nodes"], subject_examReg, subject_moduleAccount)


    graph = Graph()
    graph.parse("data/ttl/edu_courseOfStudy.ttl", format="turtle")

    with open('data/edu/erTrees.json') as json_data:
        dat = json.load(json_data)["data"]

        for examReg in dat:
            subject_examReg = HEO["examRegulation-" + examReg["identifier"]]
            graphs["examRegulation"].add((subject_examReg, RDF.type, HEO.ExamRegulation))

            regulationCode = examReg.get("cos").split("|")[5] 
            graphs["examRegulation"].add((subject_examReg, HEO.regulationCode, Literal(regulationCode)))

            # Connect the exam regulation to its course of study
            cos = examReg.get("cos")
            for subject, predicate, obj in graph.triples((None, HEO.programCampoKey, None)):
                if str(obj).startswith(cos):
                    graphs["examRegulation"].add((subject_examReg, HEO.definesProgram, subject))

            # iterate over the module accounts for each exam regulation and add them to the moduleAccount graph
            processNodes(examReg.get("tree", []), subject_examReg, None)


    graphs["examRegulation"].serialize(destination="data/ttl/edu_examRegulation.ttl", format="turtle")
    graphs["moduleAccount"].serialize(destination="data/ttl/edu_moduleAccount.ttl", format="turtle")
    graphs["moduleInRegulation"].serialize(destination="data/ttl/edu_moduleInRegulation.ttl", format="turtle")
    graphs["module"].serialize(destination="data/ttl/edu_module.ttl", format="turtle")


def readEventData():
    # read person data in order to determine responsible persons
    graph = Graph()
    graph.parse("data/ttl/opendir_person.ttl", format="turtle")

    with open('data/vz/educationEvents.json') as json_data:
        for courseSpec in ijson.items(json_data, 'data.item'):
            subject_courseSpec = HEO["courseSpec-" + courseSpec["identifier"]]
            graphs["courseSpec"].add((subject_courseSpec, RDF.type, HEO.CourseSpec))
            graphs["courseSpec"].add((subject_courseSpec, HEO.courseTitle, Literal(courseSpec["providerValues"]["event"]["title"])))
            graphs["courseSpec"].add((subject_courseSpec, HEO.courseDescription, Literal(courseSpec["description"]["de"], lang="de")))
            graphs["courseSpec"].add((subject_courseSpec, HEO.courseShortTitle, Literal(courseSpec["providerValues"]["event"]["shorttext"])))
            graphs["courseSpec"].add((subject_courseSpec, HEO.courseType, Literal(courseSpec["providerValues"]["event"]["eventtype"]["de"], lang="de")))
            graphs["courseSpec"].add((subject_courseSpec, HEO.courseFrequency, Literal(courseSpec["providerValues"]["event"]["frequency"]["de"], lang="de")))
            graphs["courseSpec"].add((subject_courseSpec, HEO.effortSWS, Literal(courseSpec["providerValues"]["event"]["semester_hours_per_week"])))

            # Add responsible Person
            for person in courseSpec["providerValues"]["event_responsible"]:
                firstname = Literal(person["firstname"])
                surname = Literal(person["surname"])

                for subject_person in graph.subjects(HEO.hasFirstName, firstname):
                    if (subject_person, HEO.hasLastName, surname) in graph:
                        graphs["courseSpec"].add((subject_courseSpec, HEO.hasResponsiblePerson, subject_person))

            # Add courseOfferings
            for offering in courseSpec["providerValues"]["courses"]:
                subject_courseOffering = HEO[f"courseOffering-{uuid4().hex}"]
                graphs["courseOffering"].add((subject_courseOffering, RDF.type, HEO.CourseOffering))
                graphs["courseOffering"].add((subject_courseOffering, HEO.courseOfferingTitle, Literal(offering["title"]["de"], lang="de")))
                graphs["courseOffering"].add((subject_courseOffering, HEO.courseOfferingShortTitle, Literal(offering["shorttext"])))
                graphs["courseOffering"].add((subject_courseOffering, HEO.offeringOf, subject_courseSpec))



                graphs["courseOffering"].add((subject_courseOffering, HEO.courseOfferingSWS, Literal(Decimal(offering["hours_per_week"])) if offering.get("hours_per_week") else Literal(Decimal(0))))
                graphs["courseOffering"].add((subject_courseOffering, HEO.courseOfferingMaxAttendees, Literal(int(offering["attendee_maximum"])) if offering.get("attendee_maximum") else Literal(0)))
                graphs["courseOffering"].add((subject_courseOffering, HEO.courseOfferingCanceled, Literal(bool(offering["cancelled"]))))
                for language in offering["teaching_language"]:
                    graphs["courseOffering"].add((subject_courseOffering, HEO.courseOfferingLanguage, Literal(language)))
                graphs["courseOffering"].add((subject_courseOffering, HEO.courseOfferingContent, Literal(offering["contents"]["de"])))
                graphs["courseOffering"].add((subject_courseOffering, HEO.courseOfferingLiterature, Literal(offering["literature"]["de"])))
                graphs["courseOffering"].add((subject_courseOffering, HEO.heldIn, HEO[f"semester-{offering['semester']}"]))
                graphs["courseOffering"].add((subject_courseOffering, HEO.courseOfferingCampoLink, Literal(offering["url"])))




            # Add connection to module
            for module in courseSpec["providerValues"]["modules"]:
                if str(module.get("module_nr")).isdigit():
                    subject_module = HEO["module-" + str(module["module_nr"]) + "-"+ slugify(module["module_name"])]
                    # print(f"subject_module: {subject_module}")
                    graphs["courseSpec"].add((subject_courseSpec, HEO.partOfModule, subject_module))

    graphs["courseSpec"].serialize(destination="data/ttl/vz_courseSpec.ttl", format="turtle")
    graphs["courseOffering"].serialize(destination="data/ttl/vz_courseOffering.ttl", format="turtle")


def readOpendirData(path: Path) -> Graph:
    # readPersonData()
    # readOrganizationData()
    # readSubjectsData()
    # readDegreeData()
    # readCourseOfStudyData()
    # readExamRegulationData()
    readEventData()
    

