from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from rdflib import Graph, Namespace, Literal
from pathlib import Path
import uvicorn

def loadGraphFromFiles(ttl_dir: Path = Path("data/ttl")) -> Graph:
    graph = Graph()
    for ttl_file in ttl_dir.glob("*.ttl"):
        graph.parse(ttl_file, format="turtle")
    return graph

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
graph = loadGraphFromFiles()
HEO = Namespace("https://mathhub.info/heo#")

class SparqlRequest(BaseModel):
    query: str


def run_query(query: str):
    result = graph.query(query)
    return {
        "results": [tuple(str(value) for value in row) for row in result]
    }

@app.post("/sparql")
def sparql_endpoint(payload: SparqlRequest):
    return run_query(payload.query)


@app.get("/competencies")
def competencies_endpoint(term: str = ""):
    normalized_term = term.strip()

    if not normalized_term:
        return {"results": []}

    escaped_term = normalized_term.replace("\\", "\\\\").replace('"', '\\"')
    query = f"""
PREFIX heo: <https://mathhub.info/heo#>

SELECT DISTINCT ?competency ?label ?resourceURI
WHERE {{
  ?competency a heo:Competency .
  OPTIONAL {{ ?competency heo:competencyLabel ?label }}
  OPTIONAL {{ ?competency heo:resourceURI ?resourceURI }}
  FILTER(CONTAINS(LCASE(STR(?label)), LCASE("{escaped_term}")))
}}
ORDER BY LCASE(STR(?label))
LIMIT 10
    """

    return run_query(query)


@app.get("/competency-modules")
def competency_modules_endpoint(competency_iri: str = ""):
    normalized_iri = competency_iri.strip()

    if not normalized_iri:
        return {"results": []}

    escaped_iri = normalized_iri.replace("\\", "\\\\").replace('"', '\\"')
    query = f"""
PREFIX heo: <https://mathhub.info/heo#>

SELECT DISTINCT ?module ?moduleTitle
WHERE {{
  BIND(<{escaped_iri}> AS ?competency)
  ?module heo:teachingPromise ?competency .
  OPTIONAL {{ ?module heo:moduleName ?moduleTitle . FILTER(lang(?moduleTitle) = "de") }}
}}
ORDER BY LCASE(STR(?moduleTitle))
    """

    return run_query(query)


@app.get("/coordinated-modules")
def coordinated_modules_endpoint(first_name: str = "", last_name: str = ""):
    normalized_first_name = first_name.strip()
    normalized_last_name = last_name.strip()

    if not normalized_first_name and not normalized_last_name:
        return {"results": []}

    filters = []

    if normalized_first_name:
        escaped_first_name = normalized_first_name.replace("\\", "\\\\").replace('"', '\\"')
        filters.append(
            f'FILTER(CONTAINS(LCASE(STR(?firstName)), LCASE("{escaped_first_name}")))'
        )

    if normalized_last_name:
        escaped_last_name = normalized_last_name.replace("\\", "\\\\").replace('"', '\\"')
        filters.append(
            f'FILTER(CONTAINS(LCASE(STR(?lastName)), LCASE("{escaped_last_name}")))'
        )

    query = f"""
PREFIX heo: <https://mathhub.info/heo#>

SELECT DISTINCT ?module ?moduleTitle
WHERE {{
    ?module a heo:Module ;
                    heo:coordinatedBy ?person .
  OPTIONAL {{ ?person heo:hasFirstName ?firstName }}
  OPTIONAL {{ ?person heo:hasLastName ?lastName }}
  {chr(10).join(filters)}
  OPTIONAL {{ ?module heo:moduleName ?moduleTitle . FILTER(lang(?moduleTitle) = "de") }}
}}
ORDER BY LCASE(STR(?moduleTitle))
    """

    return run_query(query)


@app.get("/subjects")
def subjects_endpoint(term: str = ""):
    normalized_term = term.strip()

    if not normalized_term:
        return {"results": []}

    escaped_term = normalized_term.replace("\\", "\\\\").replace('"', '\\"')
    query = f"""
PREFIX heo: <https://mathhub.info/heo#>

SELECT DISTINCT ?subject ?subjectName
WHERE {{
  ?subject a heo:Subject .
  ?subject heo:subjectName ?subjectName .
  FILTER(CONTAINS(LCASE(STR(?subjectName)), LCASE("{escaped_term}")))
}}
ORDER BY LCASE(STR(?subjectName))
LIMIT 10
    """

    return run_query(query)


@app.get("/subject-course-of-study")
def subject_course_of_study_endpoint(subject_iri: str = ""):
    normalized_iri = subject_iri.strip()

    if not normalized_iri:
        return {"results": []}

    escaped_iri = normalized_iri.replace("\\", "\\\\").replace('"', '\\"')
    query = f"""
PREFIX heo: <https://mathhub.info/heo#>

SELECT DISTINCT ?courseOfStudy ?programTitle ?studyMode ?subjectType ?enrollmentType ?degreeType ?examRegulation ?regulationCode
WHERE {{
  BIND(<{escaped_iri}> AS ?subject)
  ?courseOfStudy heo:teachesSubject ?subject .
    OPTIONAL {{ ?courseOfStudy heo:credentialForProgram ?degreeCertificate }}
    OPTIONAL {{ ?degreeCertificate heo:degreeType ?degreeType }}
  OPTIONAL {{ ?courseOfStudy heo:programTitle ?programTitle }}
  OPTIONAL {{ ?courseOfStudy heo:studyMode ?studyMode }}
  OPTIONAL {{ ?courseOfStudy heo:subjectType ?subjectType }}
  OPTIONAL {{ ?courseOfStudy heo:enrollmentType ?enrollmentType }}
    OPTIONAL {{
        ?examRegulation heo:definesProgram ?courseOfStudy ;
                                        heo:regulationCode ?regulationCode
    }}
    BIND(COALESCE(LCASE(STR(?programTitle)), "") AS ?programTitleSort)
    BIND(COALESCE(LCASE(STR(?regulationCode)), "") AS ?regulationCodeSort)
}}
ORDER BY ?programTitleSort ?regulationCodeSort
    """

    return run_query(query)


@app.get("/exam-regulation-module-accounts")
def exam_regulation_module_accounts_endpoint(exam_regulation_iri: str = ""):
        normalized_iri = exam_regulation_iri.strip()

        if not normalized_iri:
                return {"results": []}

        escaped_iri = normalized_iri.replace("\\", "\\\\").replace('"', '\\"')
        query = f"""
PREFIX heo: <https://mathhub.info/heo#>

SELECT DISTINCT ?moduleAccount ?moduleAccountName
WHERE {{
    BIND(<{escaped_iri}> AS ?examRegulation)
    ?moduleAccount heo:moduleAccountDefinedBy ?examRegulation ;
                                 heo:moduleAccountName ?moduleAccountName .
}}
ORDER BY LCASE(STR(?moduleAccountName))
        """

        return run_query(query)


@app.get("/module-account-modules")
def module_account_modules_endpoint(module_account_iri: str = ""):
        normalized_iri = module_account_iri.strip()

        if not normalized_iri:
                return {"results": []}

        escaped_iri = normalized_iri.replace("\\", "\\\\").replace('"', '\\"')
        query = f"""
PREFIX heo: <https://mathhub.info/heo#>

SELECT DISTINCT ?module ?moduleName
WHERE {{
    BIND(<{escaped_iri}> AS ?moduleAccount)
    ?moduleInRegulation heo:isInModuleAccount ?moduleAccount ;
                                            heo:basedOnModule ?module .
    OPTIONAL {{ ?module heo:moduleName ?moduleName . FILTER(lang(?moduleName) = "de") }}
}}
ORDER BY LCASE(STR(?moduleName))
        """

        return run_query(query)

if __name__ == "__main__":
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)