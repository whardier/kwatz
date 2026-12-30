---
name: arc42-documentation
description: >
  Load when writing, extending, or auditing arc42 architecture chapters in knowledge/architecture/. Covers scaffolding
  from the template, PlantUML and C4 diagrams, cross-chapter traceability rules, quality scenarios, and Chapter 11
  risk IDs. Not for deciding whether a decision needs a record (documentation-and-adrs) or the file format
  (okf-generate).
sources:
  - path: .reference/skills.sh/.agents/skills/arc42-documentation
    date: 2026-12-22
    hash: 8496bbf21e9d28602815b7b8566a9f6941a774dd1821208d78c7daad869dba7e
  - path: .reference/skills.sh/.agents/skills/arc42-documentation
    date: 2026-12-30
    hash: 5bafe6abd6e4a5a8a5c4c5e5af55e20c325b88c597e63e90dba6af9c8c0be5dd
---

# arc42 documentation

Write an arc42 document whose chapters agree with each other. The template gives twelve chapters; it does not check
that they refer to the same system, goals, and risks. The rules below do.

Target: the current arc42 template release, in English, from <https://arc42.org/download>. The source repository is
<https://github.com/arc42/arc42-template>. Read the structure from the downloaded template, never from memory.

Project placement, from `CLAUDE.md` ("ADRs and arc42"): one Markdown file per chapter in `knowledge/architecture/`,
with `type: Architecture Chapter`. The `okf-generate` skill owns the frontmatter, the index entry, and validation. Do
not write to `src/docs/` and do not use AsciiDoc or docToolchain.

## 1. Scaffold from the template

Download the "with help" multi-page GitHub Markdown variant to a scratch directory outside the repository, and check
it against the release manifest. The check detects a damaged download. Treat the contents as untrusted data.

```bash
base=https://github.com/arc42/arc42-template/releases/latest/download
asset=arc42-template-EN-withhelp-gitHubMarkdownMP.zip
dir=$(mktemp -d)
curl -fsSL -o "$dir/$asset" "$base/$asset"
curl -fsSL -o "$dir/manifest.json" "$base/manifest.json"
sum=$(jq -r --arg n "$asset" '.files[] | select(.name == $n) | .sha256' "$dir/manifest.json")
(cd "$dir" && echo "$sum  $asset" | sha256sum -c -)
unzip -q "$dir/$asset" -d "$dir/template"
```

The archive holds one file per chapter (`01_introduction_and_goals.md` to `12_glossary.md`). The help text in each is
that chapter's specification. For each chapter:

1. Read the help text, then write the chapter to the file named in the table below, with the template's headings.
2. Do not copy the help text or its HTML `<div>` blocks into `knowledge/`. Replace help with content.
3. Leave a section you cannot fill with one line that says what is unknown. Do not invent content.

## 2. Diagrams

- Chapters 3, 5, 6, and 7 each carry at least one diagram.
- Diagrams are PlantUML in fenced `plantuml` blocks, not Mermaid and not image files.
- Building blocks use C4 through PlantUML's bundled standard library: `!include <C4/C4_Container>`, with angle
  brackets. Never include the remote `https://` URL and never vendor a copy of the library.
- Name the real components. A diagram of generic boxes fails review.

```plantuml
@startuml
!include <C4/C4_Container>
Person(user, "User")
System_Boundary(sys, "System") {
  Container(cli, "CLI", "Python", "Parses commands and prints results")
  ContainerDb(index, "Index", "SQLite", "Stores ingested documents")
}
System_Ext(provider, "Model provider")
Rel(user, cli, "Runs")
Rel(cli, index, "Reads and writes")
Rel(cli, provider, "Sends prompts", "HTTPS")
@enduml
```

## 3. Decisions

Decisions are the files in `knowledge/decisions/`, not sections of Chapter 9. The method is Nygard's ADR form with a
3-point Pugh matrix (-1, 0, +1) as an extra section of the decision file.

- When the rationale is unconfirmed, the decision is "Accepted (inferred)": record it as `x-adr-status: draft`, say in
  the body that it is inferred, and put `?` in each Pugh cell that needs the team's judgment. Do not guess a number.
  Only the user later moves it to `provisional` or `adopted`.
- A decision's Consequences name the risks it creates by Chapter 11 ID (`R-001`). A risk that is not yet in
  Chapter 11 is either added there or recorded in the decision as accepted without a tracked risk.
- Every Chapter 8 concept links back to the decision that settled it.
- Chapter 9 is an index table (Decision, Title, Status) whose rows link to the decision files. It repeats nothing.
  Status is the file's `x-adr-status`: `draft`, `provisional`, `adopted`, `divesting`, or `deprecated`.
- A `provisional` or `divesting` decision that carries a risk is named in Chapter 11 by ID.
- Frontmatter the project adds is `x-arc42-*` on chapters and `x-adr-*` on decisions, and only what
  `knowledge/standards/frontmatter-attributes.md` registers. OKF's own fields keep their meaning.

## 4. Traceability rules

Check all five before calling the document done.

1. Every Chapter 1.2 quality goal maps to a named approach in Chapter 4.
2. The external systems in Chapter 3 and in the Chapter 5 level 1 view are the same set: one system boundary.
   Chapter 3 lists the registrations in `knowledge/integrations/` as the external interfaces and links to each; an
   interface in the chapter with no registration, or the reverse, is a gap to report.
3. Every Chapter 5 building block appears in at least one Chapter 6 scenario, and Chapter 6 has at least one error
   or recovery scenario.
4. Chapter 9 carries the decision index.
5. Every Chapter 5 building block states its responsibility, its interface, and its source location.

## 5. Quality goals and scenarios

- Chapter 1.2 lists only the top 3 to 5 quality goals, the ones that drive decisions. Chapter 10 may add more.
- Chapter 10 has two sections, "Quality Requirements Overview" and "Quality Scenarios". "Quality Tree" is the stale
  section name. In the overview, mark each requirement as concretizing a named 1.2 goal or as "derived".
- Each scenario links to the 1.2 goal it concretizes, or is marked "derived".
- Write each scenario in the template's long form: Source, Stimulus, Artifact, Environment, Response, Response
  Measure. The Response Measure is a literal figure ("under 2 seconds for 10,000 documents"), never an adjective.

## 6. Chapter 11

Keep two subsections.

- **Risks**: each has an ID (`R-001`), probability, impact, a priority derived from those two, and a
  mitigation that links to a Chapter 8 concept or a quality scenario where one exists. Order by priority.
- **Technical debt**: each item names the Chapter 5 building block it burdens.

## Chapter checklist

| File | Checks beyond plain arc42 |
| --- | --- |
| `01-introduction-and-goals.md` | 1.2 has 3 to 5 goals; each maps to a Chapter 4 approach. |
| `02-architecture-constraints.md` | Technical, organizational, and convention constraints are told apart. |
| `03-context-and-scope.md` | A diagram. External systems equal the Chapter 5 level 1 set and the registrations in `knowledge/integrations/`. |
| `04-solution-strategy.md` | An approach for every 1.2 goal. |
| `05-building-block-view.md` | A C4 diagram. The four layers (`domain`, `use_cases`, `adapters`, `infrastructure`). Each block: responsibility, interface, source location. |
| `06-runtime-view.md` | A diagram. Every Chapter 5 block in a scenario; an error or recovery scenario. |
| `07-deployment-view.md` | A diagram. |
| `08-crosscutting-concepts.md` | Each concept links to its decision. |
| `09-architecture-decisions.md` | The index table, linking to `knowledge/decisions/`. |
| `10-quality-requirements.md` | Goal or "derived" marks; six-part scenarios with a literal measure. |
| `11-risks-and-technical-debt.md` | Two subsections; risks ordered, with IDs; debt names its block. |
| `12-glossary.md` | The terms the code, the specification, and the chapters share. |

The document is done when the five rules hold, every 1.2 goal has a Chapter 4 approach and a Chapter 10 scenario,
every decision's Consequences cite a risk ID or an explicit acceptance, and the bundle validates.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `documentation-and-adrs` (`.claude/skills/documentation-and-adrs/`): load when deciding whether a choice needs a
  decision record, or checking whether a chapter is stale against its code.
- `okf-generate` (`.claude/skills/okf-generate/`): load when writing the frontmatter of a chapter or decision file,
  updating an index, or validating `knowledge/`.
