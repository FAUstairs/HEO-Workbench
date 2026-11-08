import requests

from collections import defaultdict
from collections import Counter


queryX = """
PREFIX heo: <http://mathhub.info/heo#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT DISTINCT ?module ?moduleTitle ?competencyLabel
WHERE {
  ?module heo:moduleTitle ?moduleTitle .
  ?module heo:teachingPromise ?competency .
  ?competency heo:competencyLabel ?competencyLabel .
}
"""

query1 = """
PREFIX heo: <http://mathhub.info/heo#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT DISTINCT ?poTitle
WHERE {
  ?module heo:moduleTitle "Künstliche Intelligenz I" .
  ?moduleInRegulation heo:basedOnModule ?module .
  ?moduleManual heo:describesModule ?moduleInRegulation .
  ?po heo:moduleManual ?moduleManual .
  ?po heo:regulationTitle ?poTitle .
  ?moduleInRegulation heo:moduleCode "894856".
}
"""

query34 = """
PREFIX heo: <http://mathhub.info/heo#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT DISTINCT ?courseSpecTitle
WHERE {
  ?courseSpec a heo:CourseSpec .
  ?person heo:hasFirstName "Osman Anil" .
  ?courseSpec heo:hasResponsiblePerson ?person .
  ?courseSpec heo:courseTitle ?courseSpecTitle .
}
"""


query_concept = """
PREFIX heo: <http://mathhub.info/heo#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT DISTINCT ?moduleName
WHERE {
  ?competency a heo:Competency ;
              heo:competencyLabel "circuit synthesis" .
  ?module heo:teachingPromise ?competency ;
              heo:moduleName ?moduleName .
  FILTER(lang(?moduleName) = "de")
}
"""

query_person = """
PREFIX heo: <http://mathhub.info/heo#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT DISTINCT ?moduleName
WHERE {
  ?module a heo:Module ;
              heo:moduleName ?moduleName .
  ?person a heo:Person ;
              heo:hasFirstName "Michael" ;
              heo:hasLastName "Kohlhase" .
  ?module heo:coordinatedBy ?person .
  FILTER(lang(?moduleName) = "de")
}
"""

response = requests.post(
    "http://127.0.0.1:8000/sparql",
    json={"query": query_person},
)


data = response.json()["results"]
print(data)

# modules = defaultdict(list)

# for row in data:
#     print(row)

# values = defaultdict(set)

# for item in data:
#     values[item[0]].add(item[1])

# duplicate_count = sum(1 for vals in values.values() if len(vals) > 1)

# print(duplicate_count)

# for row in data:
#     module_title = row[1]
#     competency_label = row[2]
#     modules[module_title].append(competency_label)

# result = dict(modules)

# modules = list(result.items())

# for i in range(len(modules)):
#     name1, labels1 = modules[i]
#     set1 = set(labels1)

#     for j in range(i + 1, len(modules)):
#         name2, labels2 = modules[j]
#         overlap = set1 & set(labels2)

#         if overlap:
#             print(f"{name1} ↔ {name2}: {sorted(overlap)}")