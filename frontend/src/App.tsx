import { useEffect, useState, type ChangeEvent, type FormEvent } from 'react';

type MenuItem = 'organization' | 'person' | 'competency' | 'coordinatedModules' | 'subject' | null;

type OrganizationRow = {
  iri: string;
  name: string;
  descriptionDe: string;
  descriptionEn: string;
  email: string;
  phone: string;
  street: string;
  zip: string;
  city: string;
  map: string;
  parentIri: string;
};

type OrganizationNode = OrganizationRow & {
  children: OrganizationNode[];
};

type RoleAssignmentRow = {
  personIri: string;
  personTitle: string;
  firstName: string;
  lastName: string;
  roleAssignmentIri: string;
  roleTitleDe: string;
  roleTitleEn: string;
  roleEmail: string;
  rolePhone: string;
  institutionName: string;
};

type RoleAssignmentNode = RoleAssignmentRow;

type PersonNode = {
  iri: string;
  title: string;
  firstName: string;
  lastName: string;
  roleAssignments: RoleAssignmentNode[];
};

type CompetencyRow = {
  iri: string;
  label: string;
  resourceURI: string;
};

type CompetencyModuleRow = {
  iri: string;
  title: string;
};

type CoordinatedModuleRow = {
  iri: string;
  title: string;
};

type SubjectRow = {
  iri: string;
  name: string;
};

type SubjectCourseOfStudyRow = {
  iri: string;
  programTitle: string;
  studyMode: string;
  subjectType: string;
  enrollmentType: string;
  degreeType: string;
  examRegulations: Array<{
    iri: string;
    code: string;
  }>;
};

type ExamRegulationModuleAccountRow = {
  iri: string;
  name: string;
};

type ModuleAccountModuleRow = {
  iri: string;
  name: string;
};

function normalizeValue(value: string | null | undefined) {
  if (value === null || value === undefined) {
    return '';
  }

  return value === 'None' ? '' : value;
}

export default function App() {
  const [activeMenuItem, setActiveMenuItem] = useState<MenuItem>(null);
  const [organizationTree, setOrganizationTree] = useState<OrganizationNode[]>([]);
  const [organizationName, setOrganizationName] = useState('');
  const [organizationOpenByDefault, setOrganizationOpenByDefault] = useState(true);
  const [personTree, setPersonTree] = useState<PersonNode[]>([]);
  const [personFirstName, setPersonFirstName] = useState('');
  const [personLastName, setPersonLastName] = useState('');
  const [personPageSize, setPersonPageSize] = useState(10);
  const [personPageIndex, setPersonPageIndex] = useState(0);
  const [personOpenByDefault, setPersonOpenByDefault] = useState(true);
  const [competencyTree, setCompetencyTree] = useState<(CompetencyRow & { modules: CompetencyModuleRow[] })[]>([]);
  const [competencyQuery, setCompetencyQuery] = useState('');
  const [isLoadingCompetencies, setIsLoadingCompetencies] = useState(false);
  const [competencyError, setCompetencyError] = useState<string | null>(null);
  const [coordinatedModuleTree, setCoordinatedModuleTree] = useState<CoordinatedModuleRow[]>([]);
  const [coordinatedModuleFirstName, setCoordinatedModuleFirstName] = useState('');
  const [coordinatedModuleLastName, setCoordinatedModuleLastName] = useState('');
  const [isLoadingCoordinatedModules, setIsLoadingCoordinatedModules] = useState(false);
  const [coordinatedModuleError, setCoordinatedModuleError] = useState<string | null>(null);
  const [subjectTree, setSubjectTree] = useState<SubjectRow[]>([]);
  const [subjectQuery, setSubjectQuery] = useState('');
  const [isLoadingSubjects, setIsLoadingSubjects] = useState(false);
  const [subjectError, setSubjectError] = useState<string | null>(null);
  const [selectedSubjectIri, setSelectedSubjectIri] = useState('');
  const [subjectCourseOfStudyTree, setSubjectCourseOfStudyTree] = useState<SubjectCourseOfStudyRow[]>([]);
  const [isLoadingSubjectCourseOfStudy, setIsLoadingSubjectCourseOfStudy] = useState(false);
  const [subjectCourseOfStudyError, setSubjectCourseOfStudyError] = useState<string | null>(null);
  const [selectedExamRegulationIri, setSelectedExamRegulationIri] = useState('');
  const [examRegulationModuleAccounts, setExamRegulationModuleAccounts] = useState<ExamRegulationModuleAccountRow[]>([]);
  const [isLoadingExamRegulationModuleAccounts, setIsLoadingExamRegulationModuleAccounts] = useState(false);
  const [examRegulationModuleAccountsError, setExamRegulationModuleAccountsError] = useState<string | null>(null);
  const [selectedModuleAccountIri, setSelectedModuleAccountIri] = useState('');
  const [moduleAccountModules, setModuleAccountModules] = useState<ModuleAccountModuleRow[]>([]);
  const [isLoadingModuleAccountModules, setIsLoadingModuleAccountModules] = useState(false);
  const [moduleAccountModulesError, setModuleAccountModulesError] = useState<string | null>(null);
  const [isLoadingOrganizations, setIsLoadingOrganizations] = useState(false);
  const [isLoadingPersons, setIsLoadingPersons] = useState(false);
  const [organizationError, setOrganizationError] = useState<string | null>(null);
  const [personError, setPersonError] = useState<string | null>(null);

  function buildOrganizationQuery() {
    return `
    PREFIX heo: <https://mathhub.info/heo#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT DISTINCT ?org ?orgName ?descriptionDe ?descriptionEn ?email ?phone ?street ?zip ?city ?map ?parent
    WHERE {
      ?org a heo:Institution .
      ?org heo:institutionName ?orgName .
      OPTIONAL { ?org heo:institutionDescription ?descriptionDe FILTER(lang(?descriptionDe) = "de") }
      OPTIONAL { ?org heo:institutionDescription ?descriptionEn FILTER(lang(?descriptionEn) = "en") }
      OPTIONAL { ?org heo:institutionEmail ?email }
      OPTIONAL { ?org heo:institutionPhone ?phone }
      OPTIONAL { ?org heo:institutionStreet ?street }
      OPTIONAL { ?org heo:institutionZIP ?zip }
      OPTIONAL { ?org heo:institutionCity ?city }
      OPTIONAL { ?org heo:institutionMap ?map }
      OPTIONAL { ?org heo:partOfInstitution ?parent }
    }
    ORDER BY ?orgName
    `;
  }

  function filterOrganizationQuery(name: string) {
    const filter = name.trim()
      ? `FILTER(CONTAINS(LCASE(STR(?orgName)), LCASE("${escapeSparqlString(name.trim())}")))`
      : '';

    return `
    PREFIX heo: <https://mathhub.info/heo#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT DISTINCT ?org ?orgName ?descriptionDe ?descriptionEn ?email ?phone ?street ?zip ?city ?map ?parent
    WHERE {
      ?org a heo:Institution .
      ?org heo:institutionName ?orgName .
      ${filter}
      OPTIONAL { ?org heo:institutionDescription ?descriptionDe FILTER(lang(?descriptionDe) = "de") }
      OPTIONAL { ?org heo:institutionDescription ?descriptionEn FILTER(lang(?descriptionEn) = "en") }
      OPTIONAL { ?org heo:institutionEmail ?email }
      OPTIONAL { ?org heo:institutionPhone ?phone }
      OPTIONAL { ?org heo:institutionStreet ?street }
      OPTIONAL { ?org heo:institutionZIP ?zip }
      OPTIONAL { ?org heo:institutionCity ?city }
      OPTIONAL { ?org heo:institutionMap ?map }
      OPTIONAL { ?org heo:partOfInstitution ?parent }
    }
    ORDER BY ?orgName
    `;
  }

  function escapeSparqlString(value: string) {
    return value.replaceAll('\\', '\\\\').replaceAll('"', '\\"');
  }

  function buildPersonQuery(firstName: string, lastName: string) {
    const filters: string[] = [];

    if (firstName.trim()) {
      filters.push(`FILTER(CONTAINS(LCASE(STR(?firstName)), LCASE("${escapeSparqlString(firstName.trim())}")))`);
    }

    if (lastName.trim()) {
      filters.push(`FILTER(CONTAINS(LCASE(STR(?lastName)), LCASE("${escapeSparqlString(lastName.trim())}")))`);
    }

    return `
    PREFIX heo: <https://mathhub.info/heo#>

    SELECT DISTINCT ?person ?personTitle ?firstName ?lastName ?roleAssignment ?roleTitleDe ?roleTitleEn ?roleEmail ?rolePhone ?institutionName
    WHERE {
      ?person a heo:Person .
      OPTIONAL { ?person heo:academicTitle ?personTitle }
      OPTIONAL { ?person heo:hasFirstName ?firstName }
      OPTIONAL { ?person heo:hasLastName ?lastName }
      ${filters.length > 0 ? filters.join('\n      ') : ''}
      OPTIONAL {
        ?person heo:hasRoleAssignment ?roleAssignment .
        OPTIONAL { ?roleAssignment heo:roleTitle ?roleTitleDe . FILTER(lang(?roleTitleDe) = "de") }
        OPTIONAL { ?roleAssignment heo:roleTitle ?roleTitleEn . FILTER(lang(?roleTitleEn) = "en") }
        OPTIONAL { ?roleAssignment heo:roleEmailAddress ?roleEmail }
        OPTIONAL { ?roleAssignment heo:rolePhone ?rolePhone }
        OPTIONAL {
          ?roleAssignment heo:atInstitution ?institution .
          OPTIONAL { ?institution heo:institutionName ?institutionName }
        }
      }
    }
    ORDER BY ?lastName ?firstName ?institutionName
    `;
  }

  async function fetchSparql(query: string) {
    const response = await fetch('http://127.0.0.1:8000/sparql', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ query }),
    });

      if (!response.ok) {
        throw new Error(`Request failed: ${response.status}`);
      }

      return response.json();
    }

  async function fetchCompetencies(term: string) {
    const response = await fetch(`http://127.0.0.1:8000/competencies?term=${encodeURIComponent(term)}`);

    if (!response.ok) {
      throw new Error(`Request failed: ${response.status}`);
    }

    return response.json();
  }

  async function fetchCompetencyModules(competencyIri: string) {
    const response = await fetch(`http://127.0.0.1:8000/competency-modules?competency_iri=${encodeURIComponent(competencyIri)}`);

    if (!response.ok) {
      throw new Error(`Request failed: ${response.status}`);
    }

    return response.json();
  }

  async function fetchCoordinatedModules(firstName: string, lastName: string) {
    const response = await fetch(
      `http://127.0.0.1:8000/coordinated-modules?first_name=${encodeURIComponent(firstName)}&last_name=${encodeURIComponent(lastName)}`,
    );

    if (!response.ok) {
      throw new Error(`Request failed: ${response.status}`);
    }

    return response.json();
  }

  async function fetchSubjects(term: string) {
    const response = await fetch(`http://127.0.0.1:8000/subjects?term=${encodeURIComponent(term)}`);

    if (!response.ok) {
      throw new Error(`Request failed: ${response.status}`);
    }

    return response.json();
  }

  async function fetchSubjectCourseOfStudy(subjectIri: string) {
    const response = await fetch(`http://127.0.0.1:8000/subject-course-of-study?subject_iri=${encodeURIComponent(subjectIri)}`);

    if (!response.ok) {
      throw new Error(`Request failed: ${response.status}`);
    }

    return response.json();
  }

  async function fetchExamRegulationModuleAccounts(examRegulationIri: string) {
    const response = await fetch(
      `http://127.0.0.1:8000/exam-regulation-module-accounts?exam_regulation_iri=${encodeURIComponent(examRegulationIri)}`,
    );

    if (!response.ok) {
      throw new Error(`Request failed: ${response.status}`);
    }

    return response.json();
  }

  async function fetchModuleAccountModules(moduleAccountIri: string) {
    const response = await fetch(
      `http://127.0.0.1:8000/module-account-modules?module_account_iri=${encodeURIComponent(moduleAccountIri)}`,
    );

    if (!response.ok) {
      throw new Error(`Request failed: ${response.status}`);
    }

    return response.json();
  }

  function buildOrganizationTree(rows: OrganizationRow[]): OrganizationNode[] {
    const nodeMap = new Map<string, OrganizationNode>();

    rows.forEach((row) => {
      nodeMap.set(row.iri, {
        ...row,
        children: [],
      });
    });

    const roots: OrganizationNode[] = [];

    nodeMap.forEach((node) => {
      if (node.parentIri && nodeMap.has(node.parentIri)) {
        nodeMap.get(node.parentIri)!.children.push(node);
      } else {
        roots.push(node);
      }
    });

    const sortNodes = (nodes: OrganizationNode[]) => {
      nodes.sort((left, right) => left.name.localeCompare(right.name));
      nodes.forEach((node) => sortNodes(node.children));
    };

    sortNodes(roots);
    return roots;
  }

  function filterOrganizationTree(nodes: OrganizationNode[], searchTerm: string): OrganizationNode[] {
    const normalizedSearchTerm = searchTerm.trim().toLowerCase();

    if (!normalizedSearchTerm) {
      return nodes;
    }

    const filterNode = (node: OrganizationNode): OrganizationNode | null => {
      const matches = node.name.toLowerCase().includes(normalizedSearchTerm);

      if (matches) {
        return node;
      }

      const filteredChildren = node.children
        .map(filterNode)
        .filter((child): child is OrganizationNode => child !== null);

      if (filteredChildren.length > 0) {
        return {
          ...node,
          children: filteredChildren,
        };
      }

      return null;
    };

    return nodes
      .map(filterNode)
      .filter((node): node is OrganizationNode => node !== null);
  }

  function buildPersonTree(rows: RoleAssignmentRow[]): PersonNode[] {
    const nodeMap = new Map<string, PersonNode>();

    rows.forEach((row) => {
      if (!nodeMap.has(row.personIri)) {
        nodeMap.set(row.personIri, {
          iri: row.personIri,
          title: row.personTitle,
          firstName: row.firstName,
          lastName: row.lastName,
          roleAssignments: [],
        });
      }

      const personNode = nodeMap.get(row.personIri);

      if (personNode && row.roleAssignmentIri && !personNode.roleAssignments.some((assignment) => assignment.roleAssignmentIri === row.roleAssignmentIri)) {
        personNode.roleAssignments.push(row);
      }
    });

    const people = [...nodeMap.values()];

    people.forEach((person) => {
      person.roleAssignments.sort((left, right) => {
        const leftTitle = left.roleTitleDe || left.roleTitleEn || left.institutionName || '';
        const rightTitle = right.roleTitleDe || right.roleTitleEn || right.institutionName || '';
        return leftTitle.localeCompare(rightTitle);
      });
    });

    people.sort((left, right) => {
      const leftName = `${left.lastName} ${left.firstName}`.trim();
      const rightName = `${right.lastName} ${right.firstName}`.trim();
      return leftName.localeCompare(rightName);
    });

    return people;
  }

  async function loadCompetencies(term: string) {
    const trimmedTerm = term.trim();

    if (!trimmedTerm) {
      setCompetencyTree([]);
      setCompetencyError(null);
      setIsLoadingCompetencies(false);
      return;
    }

    setIsLoadingCompetencies(true);
    setCompetencyError(null);

    try {
      const data = await fetchCompetencies(trimmedTerm);
      const baseRows: CompetencyRow[] = data.results.map(
        ([iri, label, resourceURI]: string[]) => ({
          iri: normalizeValue(iri),
          label: normalizeValue(label),
          resourceURI: normalizeValue(resourceURI),
        }),
      );

      const rows = await Promise.all(
        baseRows.map(async (row) => {
          const modulesData = await fetchCompetencyModules(row.iri);
          const modules: CompetencyModuleRow[] = modulesData.results.map(
            ([iri, title]: string[]) => ({
              iri: normalizeValue(iri),
              title: normalizeValue(title),
            }),
          );

          modules.sort((left, right) => left.title.localeCompare(right.title));
          return { ...row, modules };
        }),
      );

      rows.sort((left, right) => left.label.localeCompare(right.label));
      setCompetencyTree(rows);
    } catch (error) {
      setCompetencyError(error instanceof Error ? error.message : 'Unknown error');
    } finally {
      setIsLoadingCompetencies(false);
    }
  }

  async function loadCoordinatedModules(firstName: string, lastName: string) {
    const trimmedFirstName = firstName.trim();
    const trimmedLastName = lastName.trim();

    if (!trimmedFirstName && !trimmedLastName) {
      setCoordinatedModuleTree([]);
      setCoordinatedModuleError(null);
      setIsLoadingCoordinatedModules(false);
      return;
    }

    setIsLoadingCoordinatedModules(true);
    setCoordinatedModuleError(null);

    try {
      const data = await fetchCoordinatedModules(trimmedFirstName, trimmedLastName);
      const rows: CoordinatedModuleRow[] = data.results.map(([iri, title]: string[]) => ({
        iri: normalizeValue(iri),
        title: normalizeValue(title),
      }));

      rows.sort((left, right) => left.title.localeCompare(right.title));
      setCoordinatedModuleTree(rows);
    } catch (error) {
      setCoordinatedModuleError(error instanceof Error ? error.message : 'Unknown error');
    } finally {
      setIsLoadingCoordinatedModules(false);
    }
  }

  async function loadSubjects(term: string) {
    const trimmedTerm = term.trim();

    if (!trimmedTerm) {
      setSubjectTree([]);
      setSubjectError(null);
      setIsLoadingSubjects(false);
      return;
    }

    setIsLoadingSubjects(true);
    setSubjectError(null);

    try {
      const data = await fetchSubjects(trimmedTerm);
      const rows: SubjectRow[] = data.results.map(([iri, name]: string[]) => ({
        iri: normalizeValue(iri),
        name: normalizeValue(name),
      }));

      setSubjectTree(rows);
      setSelectedSubjectIri('');
      setSubjectCourseOfStudyTree([]);
      setSubjectCourseOfStudyError(null);
    } catch (error) {
      setSubjectError(error instanceof Error ? error.message : 'Unknown error');
    } finally {
      setIsLoadingSubjects(false);
    }
  }

  async function loadSubjectCourseOfStudy(subjectIri: string) {
    const trimmedSubjectIri = subjectIri.trim();

    if (!trimmedSubjectIri) {
      setSelectedSubjectIri('');
      setSubjectCourseOfStudyTree([]);
      setSubjectCourseOfStudyError(null);
      setIsLoadingSubjectCourseOfStudy(false);
      return;
    }

    setSelectedSubjectIri(trimmedSubjectIri);
    setIsLoadingSubjectCourseOfStudy(true);
    setSubjectCourseOfStudyError(null);

    try {
      const data = await fetchSubjectCourseOfStudy(trimmedSubjectIri);
      const groupedRows = new Map<string, SubjectCourseOfStudyRow>();

      data.results.forEach(([iri, programTitle, studyMode, subjectType, enrollmentType, degreeType, examRegulation, regulationCode]: string[]) => {
        const courseOfStudyIri = normalizeValue(iri);
        const existingRow = groupedRows.get(courseOfStudyIri);
        const examRegulationIri = normalizeValue(examRegulation);
        const nextRegulationCode = normalizeValue(regulationCode);

        if (!existingRow) {
          groupedRows.set(courseOfStudyIri, {
            iri: courseOfStudyIri,
            programTitle: normalizeValue(programTitle),
            studyMode: normalizeValue(studyMode),
            subjectType: normalizeValue(subjectType),
            enrollmentType: normalizeValue(enrollmentType),
            degreeType: normalizeValue(degreeType),
            examRegulations: examRegulationIri ? [{ iri: examRegulationIri, code: nextRegulationCode }] : [],
          });
          return;
        }

        if (examRegulationIri && !existingRow.examRegulations.some((regulation) => regulation.iri === examRegulationIri)) {
          existingRow.examRegulations.push({ iri: examRegulationIri, code: nextRegulationCode });
        }
      });

      const rows = [...groupedRows.values()];
      rows.sort((left, right) => left.programTitle.localeCompare(right.programTitle));
      rows.forEach((row) => row.examRegulations.sort((left, right) => left.code.localeCompare(right.code)));
      setSubjectCourseOfStudyTree(rows);
    } catch (error) {
      setSubjectCourseOfStudyError(error instanceof Error ? error.message : 'Unknown error');
    } finally {
      setIsLoadingSubjectCourseOfStudy(false);
    }
  }

  function clearExamRegulationDrilldown() {
    setSelectedExamRegulationIri('');
    setExamRegulationModuleAccounts([]);
    setExamRegulationModuleAccountsError(null);
    setSelectedModuleAccountIri('');
    setModuleAccountModules([]);
    setModuleAccountModulesError(null);
  }

  function clearModuleAccountDrilldown() {
    setSelectedModuleAccountIri('');
    setModuleAccountModules([]);
    setModuleAccountModulesError(null);
  }

  async function handleOrganizationSearch(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setActiveMenuItem('organization');
    setIsLoadingOrganizations(true);
    setOrganizationError(null);

    try {
      const data = await fetchSparql(buildOrganizationQuery());
      const rows: OrganizationRow[] = data.results.map(
        ([iri, name, descriptionDe, descriptionEn, email, phone, street, zip, city, map, parentIri]: string[]) => ({
          iri: normalizeValue(iri),
          name: normalizeValue(name),
          descriptionDe: normalizeValue(descriptionDe),
          descriptionEn: normalizeValue(descriptionEn),
          email: normalizeValue(email),
          phone: normalizeValue(phone),
          street: normalizeValue(street),
          zip: normalizeValue(zip),
          city: normalizeValue(city),
          map: normalizeValue(map),
          parentIri: normalizeValue(parentIri),
        }),
      );

      setOrganizationTree(filterOrganizationTree(buildOrganizationTree(rows), organizationName));
      setOrganizationOpenByDefault(true);
    } catch (error) {
      setOrganizationError(error instanceof Error ? error.message : 'Unknown error');
    } finally {
      setIsLoadingOrganizations(false);
    }
  }

  async function handleShowAllOrganizations() {
    setActiveMenuItem('organization');
    setIsLoadingOrganizations(true);
    setOrganizationError(null);

    try {
      const data = await fetchSparql(buildOrganizationQuery());
      const rows: OrganizationRow[] = data.results.map(
        ([iri, name, descriptionDe, descriptionEn, email, phone, street, zip, city, map, parentIri]: string[]) => ({
          iri: normalizeValue(iri),
          name: normalizeValue(name),
          descriptionDe: normalizeValue(descriptionDe),
          descriptionEn: normalizeValue(descriptionEn),
          email: normalizeValue(email),
          phone: normalizeValue(phone),
          street: normalizeValue(street),
          zip: normalizeValue(zip),
          city: normalizeValue(city),
          map: normalizeValue(map),
          parentIri: normalizeValue(parentIri),
        }),
      );

      setOrganizationTree(buildOrganizationTree(rows));
      setOrganizationOpenByDefault(false);
    } catch (error) {
      setOrganizationError(error instanceof Error ? error.message : 'Unknown error');
    } finally {
      setIsLoadingOrganizations(false);
    }
  }

  async function handlePersonSearch(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setActiveMenuItem('person');
    setIsLoadingPersons(true);
    setPersonError(null);

    try {
      const data = await fetchSparql(buildPersonQuery(personFirstName, personLastName));
      const rows: RoleAssignmentRow[] = data.results.map(
        ([personIri, personTitle, firstName, lastName, roleAssignmentIri, roleTitleDe, roleTitleEn, roleEmail, rolePhone, institutionName]: string[]) => ({
          personIri: normalizeValue(personIri),
          personTitle: normalizeValue(personTitle),
          firstName: normalizeValue(firstName),
          lastName: normalizeValue(lastName),
          roleAssignmentIri: normalizeValue(roleAssignmentIri),
          roleTitleDe: normalizeValue(roleTitleDe),
          roleTitleEn: normalizeValue(roleTitleEn),
          roleEmail: normalizeValue(roleEmail),
          rolePhone: normalizeValue(rolePhone),
          institutionName: normalizeValue(institutionName),
        }),
      );

      setPersonTree(buildPersonTree(rows));
      setPersonPageIndex(0);
      setPersonOpenByDefault(true);
    } catch (error) {
      setPersonError(error instanceof Error ? error.message : 'Unknown error');
    } finally {
      setIsLoadingPersons(false);
    }
  }

  async function handleShowAllPersons() {
    setActiveMenuItem('person');
    setIsLoadingPersons(true);
    setPersonError(null);

    try {
      const data = await fetchSparql(`
      PREFIX heo: <https://mathhub.info/heo#>

      SELECT DISTINCT ?person ?personTitle ?firstName ?lastName ?roleAssignment ?roleTitleDe ?roleTitleEn ?roleEmail ?rolePhone ?institutionName
      WHERE {
        ?person a heo:Person .
        OPTIONAL { ?person heo:academicTitle ?personTitle }
        OPTIONAL { ?person heo:hasFirstName ?firstName }
        OPTIONAL { ?person heo:hasLastName ?lastName }
        OPTIONAL {
          ?person heo:hasRoleAssignment ?roleAssignment .
          OPTIONAL { ?roleAssignment heo:roleTitle ?roleTitleDe . FILTER(lang(?roleTitleDe) = "de") }
          OPTIONAL { ?roleAssignment heo:roleTitle ?roleTitleEn . FILTER(lang(?roleTitleEn) = "en") }
          OPTIONAL { ?roleAssignment heo:roleEmailAddress ?roleEmail }
          OPTIONAL { ?roleAssignment heo:rolePhone ?rolePhone }
          OPTIONAL {
            ?roleAssignment heo:atInstitution ?institution .
            OPTIONAL { ?institution heo:institutionName ?institutionName }
          }
        }
      }
      ORDER BY ?lastName ?firstName ?institutionName
      `);

      const rows: RoleAssignmentRow[] = data.results.map(
        ([personIri, personTitle, firstName, lastName, roleAssignmentIri, roleTitleDe, roleTitleEn, roleEmail, rolePhone, institutionName]: string[]) => ({
          personIri: normalizeValue(personIri),
          personTitle: normalizeValue(personTitle),
          firstName: normalizeValue(firstName),
          lastName: normalizeValue(lastName),
          roleAssignmentIri: normalizeValue(roleAssignmentIri),
          roleTitleDe: normalizeValue(roleTitleDe),
          roleTitleEn: normalizeValue(roleTitleEn),
          roleEmail: normalizeValue(roleEmail),
          rolePhone: normalizeValue(rolePhone),
          institutionName: normalizeValue(institutionName),
        }),
      );

      setPersonTree(buildPersonTree(rows));
      setPersonPageIndex(0);
      setPersonOpenByDefault(false);
    } catch (error) {
      setPersonError(error instanceof Error ? error.message : 'Unknown error');
    } finally {
      setIsLoadingPersons(false);
    }
  }

  async function handleCoordinatedModuleSearch(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setActiveMenuItem('coordinatedModules');
    void loadCoordinatedModules(coordinatedModuleFirstName, coordinatedModuleLastName);
  }

  async function loadExamRegulationModuleAccounts(examRegulationIri: string) {
    const trimmedExamRegulationIri = examRegulationIri.trim();

    if (!trimmedExamRegulationIri) {
      setSelectedExamRegulationIri('');
      setExamRegulationModuleAccounts([]);
      setExamRegulationModuleAccountsError(null);
      setIsLoadingExamRegulationModuleAccounts(false);
      return;
    }

    setSelectedExamRegulationIri(trimmedExamRegulationIri);
    setSelectedModuleAccountIri('');
    setModuleAccountModules([]);
    setModuleAccountModulesError(null);
    setIsLoadingExamRegulationModuleAccounts(true);
    setExamRegulationModuleAccountsError(null);

    try {
      const data = await fetchExamRegulationModuleAccounts(trimmedExamRegulationIri);
      const rows: ExamRegulationModuleAccountRow[] = data.results.map(([iri, name]: string[]) => ({
        iri: normalizeValue(iri),
        name: normalizeValue(name),
      }));

      rows.sort((left, right) => left.name.localeCompare(right.name));
      setExamRegulationModuleAccounts(rows);
    } catch (error) {
      setExamRegulationModuleAccountsError(error instanceof Error ? error.message : 'Unknown error');
    } finally {
      setIsLoadingExamRegulationModuleAccounts(false);
    }
  }

  async function loadModuleAccountModules(moduleAccountIri: string) {
    const trimmedModuleAccountIri = moduleAccountIri.trim();

    if (!trimmedModuleAccountIri) {
      setSelectedModuleAccountIri('');
      setModuleAccountModules([]);
      setModuleAccountModulesError(null);
      setIsLoadingModuleAccountModules(false);
      return;
    }

    setSelectedModuleAccountIri(trimmedModuleAccountIri);
    setIsLoadingModuleAccountModules(true);
    setModuleAccountModulesError(null);

    try {
      const data = await fetchModuleAccountModules(trimmedModuleAccountIri);
      const rows: ModuleAccountModuleRow[] = data.results.map(([iri, name]: string[]) => ({
        iri: normalizeValue(iri),
        name: normalizeValue(name),
      }));

      rows.sort((left, right) => left.name.localeCompare(right.name));
      setModuleAccountModules(rows);
    } catch (error) {
      setModuleAccountModulesError(error instanceof Error ? error.message : 'Unknown error');
    } finally {
      setIsLoadingModuleAccountModules(false);
    }
  }

  useEffect(() => {
    if (activeMenuItem !== 'competency') {
      return;
    }

    const trimmedTerm = competencyQuery.trim();

    if (!trimmedTerm) {
      setCompetencyTree([]);
      setCompetencyError(null);
      setIsLoadingCompetencies(false);
      return;
    }

    const timeoutId = window.setTimeout(() => {
      void loadCompetencies(trimmedTerm);
    }, 250);

    return () => window.clearTimeout(timeoutId);
  }, [activeMenuItem, competencyQuery]);

  useEffect(() => {
    if (activeMenuItem !== 'subject') {
      return;
    }

    const trimmedTerm = subjectQuery.trim();

    if (!trimmedTerm) {
      setSubjectTree([]);
      setSubjectError(null);
      setSelectedSubjectIri('');
      setSubjectCourseOfStudyTree([]);
      setSubjectCourseOfStudyError(null);
      setIsLoadingSubjects(false);
      return;
    }

    const timeoutId = window.setTimeout(() => {
      void loadSubjects(trimmedTerm);
    }, 250);

    return () => window.clearTimeout(timeoutId);
  }, [activeMenuItem, subjectQuery]);

  function handleCompetencyQueryChange(event: ChangeEvent<HTMLInputElement>) {
    setActiveMenuItem('competency');
    setCompetencyQuery(event.target.value);
  }

  function handleSubjectQueryChange(event: ChangeEvent<HTMLInputElement>) {
    setActiveMenuItem('subject');
    setSubjectQuery(event.target.value);
  }

  function handleSubjectClick(subjectIri: string) {
    setActiveMenuItem('subject');

    if (selectedSubjectIri === subjectIri) {
      setSelectedSubjectIri('');
      setSubjectCourseOfStudyTree([]);
      setSubjectCourseOfStudyError(null);
      clearExamRegulationDrilldown();
      return;
    }

    clearExamRegulationDrilldown();
    void loadSubjectCourseOfStudy(subjectIri);
  }

  function handleExamRegulationClick(examRegulationIri: string) {
    if (selectedExamRegulationIri === examRegulationIri) {
      clearExamRegulationDrilldown();
      return;
    }

    clearExamRegulationDrilldown();
    void loadExamRegulationModuleAccounts(examRegulationIri);
  }

  function handleModuleAccountClick(moduleAccountIri: string) {
    if (selectedModuleAccountIri === moduleAccountIri) {
      clearModuleAccountDrilldown();
      return;
    }

    clearModuleAccountDrilldown();
    void loadModuleAccountModules(moduleAccountIri);
  }

  const totalPersonPages = Math.max(1, Math.ceil(personTree.length / personPageSize));
  const currentPersonPageIndex = Math.min(personPageIndex, totalPersonPages - 1);
  const visiblePersons = personTree.slice(currentPersonPageIndex * personPageSize, (currentPersonPageIndex + 1) * personPageSize);

  function handlePreviousPersonPage() {
    setPersonPageIndex((current) => Math.max(0, current - 1));
  }

  function handleNextPersonPage() {
    setPersonPageIndex((current) => Math.min(totalPersonPages - 1, current + 1));
  }

  function renderOrganizationNode(node: OrganizationNode) {
    return (
      <li key={node.iri} className="organization-node">
        <details className="organization-dropdown" open={organizationOpenByDefault}>
          <summary className="organization-summary">
            <div>
              <h3>{node.name}</h3>
              {node.descriptionDe && <p>{node.descriptionDe}</p>}
              {!node.descriptionDe && node.descriptionEn && <p>{node.descriptionEn}</p>}
            </div>
          </summary>

          <div className="organization-card">
            <div className="organization-meta">
              {node.email && <span>{node.email}</span>}
              {node.phone && <span>{node.phone}</span>}
              {(node.street || node.zip || node.city) && (
                <span>{[node.street, node.zip, node.city].filter(Boolean).join(', ')}</span>
              )}
              {node.map && (
                <a href={node.map} target="_blank" rel="noreferrer">
                  Map
                </a>
              )}
            </div>
          </div>

          {node.children.length > 0 && (
            <ul className="organization-children">
              {node.children.map(renderOrganizationNode)}
            </ul>
          )}
        </details>
      </li>
    );
  }

  function renderPersonNode(node: PersonNode) {
    return (
      <li key={node.iri} className="organization-node">
        <details className="organization-dropdown" open={personOpenByDefault}>
          <summary className="organization-summary">
            <div>
              <h3>{[node.title, node.firstName, node.lastName].filter(Boolean).join(' ')}</h3>
              {(node.firstName || node.lastName) && <p>{[node.firstName, node.lastName].filter(Boolean).join(' ')}</p>}
            </div>
          </summary>

          <div className="organization-card">
            <div className="organization-meta">
              {node.title && <span>{node.title}</span>}
              {node.roleAssignments.length > 0 && <span>{node.roleAssignments.length} role assignments</span>}
            </div>
          </div>

          {node.roleAssignments.length > 0 && (
            <ul className="organization-children">
              {node.roleAssignments.map(renderRoleAssignmentNode)}
            </ul>
          )}
        </details>
      </li>
    );
  }

  function renderRoleAssignmentNode(node: RoleAssignmentNode) {
    return (
      <li key={node.roleAssignmentIri} className="organization-node">
        <details className="organization-dropdown" open={personOpenByDefault}>
          <summary className="organization-summary">
            <div>
              <h3>{node.roleTitleDe || node.roleTitleEn || 'Role assignment'}</h3>
              {node.roleTitleDe && node.roleTitleEn && node.roleTitleDe !== node.roleTitleEn && (
                <p>{node.roleTitleEn}</p>
              )}
            </div>
          </summary>

          <div className="organization-card">
            <div className="organization-meta">
              {node.institutionName && <span>{node.institutionName}</span>}
              {node.roleEmail && <span>{node.roleEmail}</span>}
              {node.rolePhone && <span>{node.rolePhone}</span>}
            </div>
          </div>
        </details>
      </li>
    );
  }

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <p className="eyebrow">DigitalTwin2</p>
        <h1>Menu</h1>

        <nav className="menu" aria-label="Main navigation">
          <form className={activeMenuItem === 'organization' ? 'organization-search active' : 'organization-search'} onSubmit={handleOrganizationSearch}>
            <label className="person-search-label" htmlFor="organization-name">
              Organization search
            </label>
            <input
              id="organization-name"
              className="person-search-input"
              type="text"
              placeholder="Institution name"
              value={organizationName}
              onChange={(event) => setOrganizationName(event.target.value)}
            />
            <button type="submit" className="menu-button person-search-button">
              Search
            </button>
          </form>
          <button type="button" className="menu-button" onClick={handleShowAllOrganizations}>
            Show all organizations
          </button>
          <form className={activeMenuItem === 'person' ? 'person-search active' : 'person-search'} onSubmit={handlePersonSearch}>
            <label className="person-search-label" htmlFor="person-first-name">
              Person search
            </label>
            <input
              id="person-first-name"
              className="person-search-input"
              type="text"
              placeholder="First name"
              value={personFirstName}
              onChange={(event) => setPersonFirstName(event.target.value)}
            />
            <input
              className="person-search-input"
              type="text"
              placeholder="Last name"
              value={personLastName}
              onChange={(event) => setPersonLastName(event.target.value)}
            />
            <button type="submit" className="menu-button person-search-button">
              Search
            </button>
          </form>
          <button type="button" className="menu-button" onClick={handleShowAllPersons}>
            Show all persons
          </button>
          <form className={activeMenuItem === 'competency' ? 'person-search active' : 'person-search'} onSubmit={(event) => event.preventDefault()}>
            <label className="person-search-label" htmlFor="competency-query">
              Competency search
            </label>
            <input
              id="competency-query"
              className="person-search-input"
              type="text"
              placeholder="Enter a competency label"
              value={competencyQuery}
              onChange={handleCompetencyQueryChange}
            />
          </form>
          <form className={activeMenuItem === 'coordinatedModules' ? 'person-search active' : 'person-search'} onSubmit={handleCoordinatedModuleSearch}>
            <label className="person-search-label" htmlFor="coordinated-module-first-name">
              Modules by person
            </label>
            <input
              id="coordinated-module-first-name"
              className="person-search-input"
              type="text"
              placeholder="First name"
              value={coordinatedModuleFirstName}
              onChange={(event) => setCoordinatedModuleFirstName(event.target.value)}
            />
            <input
              className="person-search-input"
              type="text"
              placeholder="Last name"
              value={coordinatedModuleLastName}
              onChange={(event) => setCoordinatedModuleLastName(event.target.value)}
            />
            <button type="submit" className="menu-button person-search-button">
              Search
            </button>
          </form>
          <form className={activeMenuItem === 'subject' ? 'person-search active' : 'person-search'} onSubmit={(event) => event.preventDefault()}>
            <label className="person-search-label" htmlFor="subject-query">
              Subject search
            </label>
            <input
              id="subject-query"
              className="person-search-input"
              type="text"
              placeholder="Enter a subject name"
              value={subjectQuery}
              onChange={handleSubjectQueryChange}
            />
          </form>
        </nav>
      </aside>

      <section className="card">
        {activeMenuItem && (
          <>
            <p className="eyebrow">Current view</p>
            <h2>
              {activeMenuItem === 'organization'
                ? 'Organization'
                : activeMenuItem === 'person'
                  ? 'Person'
                  : activeMenuItem === 'competency'
                    ? 'Competency'
                    : activeMenuItem === 'coordinatedModules'
                      ? 'Coordinated Modules'
                      : 'Subject'}
            </h2>
          </>
        )}
        {!activeMenuItem ? null : activeMenuItem === 'organization' ? (
          <>
            {isLoadingOrganizations && <p>Loading organizations...</p>}
            {organizationError && <p>{organizationError}</p>}
            {!isLoadingOrganizations && !organizationError && organizationTree.length > 0 && (
              <ul className="organization-tree">{organizationTree.map(renderOrganizationNode)}</ul>
            )}
            {!isLoadingOrganizations && !organizationError && organizationTree.length === 0 && (
              <p>Click Organization search or Show all organizations to load the hierarchy from the triplestore.</p>
            )}
          </>
        ) : activeMenuItem === 'person' ? (
          isLoadingPersons ? (
            <p>Loading persons...</p>
          ) : personError ? (
            <p>{personError}</p>
          ) : personTree.length > 0 ? (
            <>
              <div className="pagination-bar">
                <label className="pagination-size">
                  Per page
                  <input
                    type="number"
                    min={1}
                    max={100}
                    value={personPageSize}
                    onChange={(event) => {
                      const nextSize = Number(event.target.value) || 1;
                      setPersonPageSize(Math.max(1, nextSize));
                      setPersonPageIndex(0);
                    }}
                  />
                </label>
                <div className="pagination-controls">
                  <button type="button" className="menu-button" onClick={handlePreviousPersonPage} disabled={currentPersonPageIndex === 0}>
                    Back
                  </button>
                  <span className="pagination-info">
                    Page {currentPersonPageIndex + 1} of {totalPersonPages}
                  </span>
                  <button type="button" className="menu-button" onClick={handleNextPersonPage} disabled={currentPersonPageIndex >= totalPersonPages - 1}>
                    Next
                  </button>
                </div>
              </div>
              <ul className="organization-tree">{visiblePersons.map(renderPersonNode)}</ul>
            </>
          ) : (
            <p>Use Person search or Show all persons to load people and their role assignments from the triplestore.</p>
          )
        ) : activeMenuItem === 'coordinatedModules' ? (
          isLoadingCoordinatedModules ? (
            <p>Loading modules...</p>
          ) : coordinatedModuleError ? (
            <p>{coordinatedModuleError}</p>
          ) : coordinatedModuleTree.length > 0 ? (
            <ul className="organization-tree">
              {coordinatedModuleTree.map((module) => (
                <li key={module.iri} className="organization-node">
                  <details className="organization-dropdown" open>
                    <summary className="organization-summary">
                      <div>
                        <h3>{module.title || 'Module'}</h3>
                      </div>
                    </summary>
                    <div className="organization-card">
                      <div className="organization-meta">
                        <details className="competency-uri-details" open>
                          <summary>Module URI</summary>
                          <a href={module.iri} target="_blank" rel="noreferrer">
                            {module.iri}
                          </a>
                        </details>
                      </div>
                    </div>
                  </details>
                </li>
              ))}
            </ul>
          ) : coordinatedModuleFirstName.trim() || coordinatedModuleLastName.trim() ? (
            <p>No modules coordinated by this person were found.</p>
          ) : (
            <p>Enter a first and/or last name to search coordinated modules.</p>
          )
        ) : activeMenuItem === 'subject' ? (
          isLoadingSubjects ? (
            <p>Loading subjects...</p>
          ) : subjectError ? (
            <p>{subjectError}</p>
          ) : subjectTree.length > 0 ? (
            <ul className="organization-tree">
              {subjectTree.map((subject) => (
                <li key={subject.iri} className="organization-node">
                  <button type="button" className="subject-result-button" onClick={() => handleSubjectClick(subject.iri)}>
                    <div className="subject-result-summary">
                      <div>
                        <h3>{subject.name}</h3>
                      </div>
                    </div>
                  </button>
                  {selectedSubjectIri === subject.iri && (
                    <div className="subject-course-box">
                      {isLoadingSubjectCourseOfStudy ? (
                        <p>Loading course of study...</p>
                      ) : subjectCourseOfStudyError ? (
                        <p>{subjectCourseOfStudyError}</p>
                      ) : subjectCourseOfStudyTree.length > 0 ? (
                        <ul className="organization-children">
                          {subjectCourseOfStudyTree.map((courseOfStudy) => (
                            <li key={courseOfStudy.iri} className="organization-node">
                              <details className="organization-dropdown" open>
                                <summary className="organization-summary">
                                  <div>
                                    <h3>{courseOfStudy.programTitle || 'Course of study'}</h3>
                                  </div>
                                </summary>
                                <div className="organization-card subject-course-card">
                                  <div className="organization-meta">
                                    {courseOfStudy.studyMode && <span><strong>Study mode:</strong> {courseOfStudy.studyMode}</span>}
                                    {courseOfStudy.subjectType && <span><strong>Subject type:</strong> {courseOfStudy.subjectType}</span>}
                                    {courseOfStudy.enrollmentType && <span><strong>Enrollment type:</strong> {courseOfStudy.enrollmentType}</span>}
                                    {courseOfStudy.degreeType && <span><strong>Degree type:</strong> {courseOfStudy.degreeType}</span>}
                                    {courseOfStudy.iri && <span><strong>Course of study URI:</strong> <a href={courseOfStudy.iri} target="_blank" rel="noreferrer">{courseOfStudy.iri}</a></span>}
                                  </div>
                                  {courseOfStudy.examRegulations.length > 0 && (
                                    <div className="subject-regulation-buttons">
                                      {courseOfStudy.examRegulations.map((regulation) => (
                                        <button
                                          key={`${courseOfStudy.iri}-${regulation.iri}`}
                                          type="button"
                                          className="subject-regulation-button"
                                          onClick={() => handleExamRegulationClick(regulation.iri)}
                                        >
                                          {regulation.code || 'Exam regulation'}
                                        </button>
                                      ))}
                                    </div>
                                  )}
                                  {selectedExamRegulationIri && courseOfStudy.examRegulations.some((regulation) => regulation.iri === selectedExamRegulationIri) && (
                                    <div className="subject-course-nested-box">
                                      {isLoadingExamRegulationModuleAccounts ? (
                                        <p>Loading module accounts...</p>
                                      ) : examRegulationModuleAccountsError ? (
                                        <p>{examRegulationModuleAccountsError}</p>
                                      ) : examRegulationModuleAccounts.length > 0 ? (
                                        <div className="subject-nested-list">
                                          {examRegulationModuleAccounts.map((moduleAccount) => (
                                            <div key={moduleAccount.iri} className="subject-nested-item">
                                              <button
                                                type="button"
                                                className="subject-regulation-button"
                                                onClick={() => handleModuleAccountClick(moduleAccount.iri)}
                                              >
                                                {moduleAccount.name || 'Module account'}
                                              </button>
                                              {selectedModuleAccountIri === moduleAccount.iri && (
                                                <div className="subject-course-nested-box subject-module-box">
                                                  {isLoadingModuleAccountModules ? (
                                                    <p>Loading modules...</p>
                                                  ) : moduleAccountModulesError ? (
                                                    <p>{moduleAccountModulesError}</p>
                                                  ) : moduleAccountModules.length > 0 ? (
                                                    <div className="subject-regulation-buttons">
                                                      {moduleAccountModules.map((module) => (
                                                        <button key={module.iri} type="button" className="subject-regulation-button">
                                                          {module.name || 'Module'}
                                                        </button>
                                                      ))}
                                                    </div>
                                                  ) : (
                                                    <p>No modules found for this module account.</p>
                                                  )}
                                                </div>
                                              )}
                                            </div>
                                          ))}
                                        </div>
                                      ) : (
                                        <p>No module accounts found for this exam regulation.</p>
                                      )}
                                    </div>
                                  )}
                                </div>
                              </details>
                            </li>
                          ))}
                        </ul>
                      ) : (
                        <p>No course of study found for this subject.</p>
                      )}
                    </div>
                  )}
                </li>
              ))}
            </ul>
          ) : subjectQuery.trim() ? (
            <p>No subjects were found for that name substring.</p>
          ) : (
            <p>Enter a subject name to search the triplestore.</p>
          )
        ) : isLoadingCompetencies ? (
          <p>Loading competencies...</p>
        ) : competencyError ? (
          <p>{competencyError}</p>
        ) : competencyTree.length > 0 ? (
          <ul className="organization-tree">
            {competencyTree.map((node) => (
              <li key={node.iri} className="organization-node">
                <details className="organization-dropdown" open>
                  <summary className="organization-summary">
                    <div>
                      <h3>{node.label || 'Competency'}</h3>
                    </div>
                  </summary>
                  <div className="organization-card">
                    <div className="organization-meta">
                      <details className="competency-uri-details" open>
                        <summary>Competency URI</summary>
                        <span>{node.iri}</span>
                      </details>
                      {node.resourceURI && (
                        <details className="competency-uri-details" open>
                          <summary>Resource URI</summary>
                          <a href={node.resourceURI} target="_blank" rel="noreferrer">
                            {node.resourceURI}
                          </a>
                        </details>
                      )}
                    </div>
                  </div>
                  {node.modules.length > 0 && (
                    <div className="organization-card" style={{ marginTop: '16px' }}>
                      <h3>Modules</h3>
                      <ul className="organization-children">
                        {node.modules.map((module) => (
                          <li key={module.iri} className="organization-node">
                            <details className="organization-dropdown" open>
                              <summary className="organization-summary">
                                <div>
                                  <h3>{module.title || 'Module'}</h3>
                                </div>
                              </summary>
                              <div className="organization-card">
                                <div className="organization-meta">
                                  <details className="competency-uri-details" open>
                                    <summary>Module URI</summary>
                                    <a href={module.iri} target="_blank" rel="noreferrer">
                                      {module.iri}
                                    </a>
                                  </details>
                                </div>
                              </div>
                            </details>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </details>
              </li>
            ))}
          </ul>
        ) : competencyQuery.trim() ? (
          <p>No competencies were found for that label substring.</p>
        ) : (
          <p>Enter a competency label to search the triplestore.</p>
        )}
      </section>
    </main>
  );
}