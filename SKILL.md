---
name: pdf-to-obsidian-notes
description: Read, triage, summarize, and convert local PDF files into Obsidian-compatible Markdown notes. Use when the user provides a PDF path and wants a structured Markdown note saved into an Obsidian vault, especially for academic papers, textbook chapters, technical reports, course materials, or research documents.
---
# PDF to Obsidian Notes Skill

## Purpose

Use this skill to convert a source PDF into an accurate, editable, Obsidian-compatible Markdown note.

The source PDF and the Obsidian vault may be located in different folders or drives.

The goal is not only to summarize the PDF, but to create a traceable knowledge note that preserves:

* document metadata;
* document structure;
* key claims;
* page-level evidence;
* important figures and tables;
* uncertainty;
* follow-up questions;
* reusable concepts for future linking;
* the original PDF path;
* the final Markdown note path.

## Output language rules

By default, write the generated Obsidian Markdown note in Chinese for readability.

Keep these items in English or original form when appropriate:

* YAML frontmatter keys, such as `title`, `authors`, `pdf_path`, and `reading_mode`;
* paper titles, author names, DOI, software names, dataset names, and exact quoted terms;
* technical abbreviations such as PDF, DOI, RNA, DNA, GPU, AI, ML, RDME, CME, ODE, and 4DWCM.

For technical terms, prefer Chinese with the original English term in parentheses on first use, for example:

```markdown
[[全细胞模型]]（whole-cell model）
[[反应-扩散主方程]]（reaction-diffusion master equation, RDME）
```

Translate Markdown section headings and explanatory prose into Chinese unless the user explicitly asks for English output.

## Input contract

This skill supports separate input and output locations.

The user may provide:

* `pdf_path`: absolute or relative path to the source PDF.
* `vault_path`: absolute path to the Obsidian vault.
* `note_subdir`: optional folder inside the Obsidian vault where the Markdown note should be saved.
* `mode`: `quick`, `deep`, `literature`, `exam`, or `implementation`.
* `output_filename`: optional Markdown filename.
* `extract_overview_figure`: optional boolean. Default to `true` for `literature`, `deep`, and `implementation` modes.

The source PDF does not need to be inside the Obsidian vault.

Example user input:

```text
Use $pdf-to-obsidian-notes.

PDF path:
C:\Users\Username\Downloads\paper.pdf

Obsidian vault:
D:\Obsidian\MyVault

Output folder:
Literature Notes

Mode:
literature
```

## Path handling rules

Before processing:

* verify that `pdf_path` exists;
* verify that `vault_path` exists;
* create `note_subdir` inside the vault if it does not exist;
* do not move, rename, delete, or modify the original PDF;
* do not overwrite an existing Markdown note unless the user explicitly asks;
* if a filename conflict exists, create a safe filename with a numeric suffix;
* preserve user-provided Windows paths;
* quote paths that contain spaces;
* prefer absolute paths when possible.

For Windows paths, accept both of these forms:

```text
C:\Users\Username\Downloads\paper.pdf
```

```text
"C:\Users\Username\Downloads\paper with spaces.pdf"
```

Do not assume that the PDF location and Obsidian vault location are the same.

## Default path behavior

If `pdf_path` is missing, ask the user for the PDF path.

If `vault_path` is missing:

1. Check whether a local configuration file exists at:

```text
references/local-paths.md
```

2. If a default vault path is defined there, use it.
3. Otherwise ask the user for the Obsidian vault path.

If `note_subdir` is missing, choose based on document type:

| Document type               | Default folder     |
| --------------------------- | ------------------ |
| Academic paper              | `Literature Notes` |
| Book chapter                | `Reading Notes`    |
| Technical report            | `Reading Notes`    |
| Course material             | `Course Notes`     |
| Protocol or method document | `Method Notes`     |
| Unknown document type       | `Reading Notes`    |

## Output location rules

The final Markdown note must be saved under:

```text
{{vault_path}}\{{note_subdir}}\{{output_filename}}.md
```

Example:

```text
D:\Obsidian\MyVault\Literature Notes\2024 - Smith - Astrocyte Glycogen During Hypoglycemia.md
```

Do not copy the PDF into the vault unless the user explicitly requests it.

The YAML frontmatter must include both the source PDF path and the note path:

```yaml
pdf_path: "C:\\Users\\Username\\Downloads\\paper.pdf"
note_path: "D:\\Obsidian\\MyVault\\Literature Notes\\note.md"
```

If the user wants the PDF copied into the vault, place it under a clearly named attachment folder such as:

```text
Attachments/PDFs
```

and update the frontmatter accordingly.

## Filename rules

If the user provides `output_filename`, use it after sanitizing invalid filename characters.

If the user does not provide `output_filename`, generate one using this priority order:

1. For academic papers:

```text
YYYY - FirstAuthor - ShortTitle.md
```

2. For book chapters:

```text
BookTitle - ChapterNumber - ShortChapterTitle.md
```

3. For course materials:

```text
CourseName - LectureNumber - ShortTopic.md
```

4. If metadata is incomplete:

```text
YYYY-MM-DD - ShortTitle.md
```

5. If title is unknown:

```text
YYYY-MM-DD - PDF Note.md
```

Sanitize filenames by removing or replacing:

```text
\ / : * ? " < > |
```

Do not create extremely long filenames. Prefer concise, readable filenames.

## Core workflow

Always follow this workflow unless the user explicitly requests a different workflow.

### 1. Triage the PDF before summarizing

Before writing any summary, inspect the PDF and determine:

* document type: paper, book chapter, report, thesis, slides, protocol, manual, or other;
* whether the PDF is text-based or scanned;
* whether OCR may be required;
* approximate page count;
* title;
* authors;
* year;
* DOI, if available;
* abstract or executive summary;
* section headings;
* presence of figures;
* presence of tables;
* presence of equations;
* presence of appendices;
* presence of supplementary sections;
* whether extracted page numbers match visible page numbers.

If the PDF appears scanned, image-heavy, corrupted, or poorly extracted, explicitly warn that extraction quality may be limited.

Do not invent missing metadata.

Do not summarize the PDF before triage.

### 2. Choose the correct reading mode

Use one of these modes unless the user specifies otherwise.

| Mode             | Use case                                   | Output focus                                                                 |
| ---------------- | ------------------------------------------ | ---------------------------------------------------------------------------- |
| `quick`          | Fast overview                              | topic, relevance, core takeaway, whether worth deep reading                  |
| `deep`           | Detailed reading                           | structure, argument, concepts, evidence, limitations                         |
| `literature`     | Academic papers                            | research question, hypothesis, methods, results, limitations, citation value |
| `exam`           | Course materials                           | definitions, mechanisms, comparison tables, likely exam questions            |
| `implementation` | Method-heavy papers or technical documents | algorithm, pipeline, parameters, reproducibility risks                       |

Default mode selection:

* Use `literature` for research papers.
* Use `deep` for book chapters, reports, and technical documents.
* Use `exam` for lecture slides, textbook chapters, and course materials.
* Use `implementation` for method-heavy papers, algorithm papers, computational workflows, or reproducibility tasks.
* Use `quick` only when the user asks for a fast overview.

### 3. Extract document structure first

Before summarizing content, recover the document structure:

* title;
* authors;
* source;
* year;
* DOI, if available;
* abstract or executive summary;
* section headings;
* subsection headings;
* figure captions;
* table captions;
* conclusion;
* references or bibliography.

Use the recovered structure to guide the Markdown note.

If the structure cannot be reliably extracted, state this limitation and create a best-effort structure based on the visible content.

### 4. Summarize with page-level evidence

For every major claim, include page-level evidence when available.

Acceptable format:

```markdown
- The paper argues that astrocytic glycogen can buffer neuronal energy stress during hypoglycemia. (p. 12)
```

or:

```markdown
| Claim | Evidence | Page |
|---|---|---|
| Astrocytic glycogen may support neuronal metabolism during hypoglycemia. | The authors describe glycogen-derived substrates as an emergency support mechanism. | p. 12 |
```

Distinguish clearly between:

* author claims;
* direct evidence;
* assistant interpretation;
* uncertainty;
* possible implications for the user's work.

Never fabricate:

* page numbers;
* title;
* authors;
* year;
* DOI;
* sample size;
* method details;
* statistical results;
* conclusions;
* limitations.

If page-level evidence is unavailable, write:

```text
Evidence: not page-resolved
```

### 5. Handle figures and tables carefully

Important figures are not only evidence; they are reading entry points. For each paper, extract and explain only the main overview figure by default.

The overview figure means the single figure that best summarizes the paper's method, task design, model architecture, experimental logic, pipeline, framework, or main conceptual contribution.

Selection rules:

* Prefer a graphical abstract or visual abstract when it is a true method/framework overview.
* Prefer an explicitly named overview, pipeline, framework, architecture, model, task design, or experimental design figure.
* Use Figure 1 only if Figure 1 is itself the overview figure.
* Do not automatically extract the first image or first figure.
* Do not extract multiple figures by default. Add other figures only when the user explicitly asks or when no single overview figure can explain the paper.

When possible, screenshot the rendered PDF page rather than extracting raw embedded image objects. A PDF screenshot preserves page background, labels, vector rendering, transparency, and layout more reliably.

Use:

```bash
scripts/extract_overview_figure.py "<pdf_path>" --vault "<vault_path>" --page <page_number> --prefix "<note_stem>"
```

If the overview figure occupies only part of the page, render the page first, inspect it, then rerun with `--crop left,top,right,bottom`. The crop can use ratios from 0 to 1:

```bash
scripts/extract_overview_figure.py "<pdf_path>" --vault "<vault_path>" --page <page_number> --crop 0.05,0.15,0.60,0.72 --prefix "<note_stem>"
```

Save overview screenshots under the vault, preferably:

```text
_asset/pdf-overview-figures/<pdf-or-note-stem>/
```

Only if page screenshot rendering fails, fall back to embedded image extraction:

Use:

```bash
scripts/extract_pdf_images.py "<pdf_path>" --vault "<vault_path>" --pages "<page_numbers>" --prefix "<note_stem>"
```

Save fallback extracted images under the vault, preferably:

```text
_asset/pdf-extracts/<pdf-or-note-stem>/
```

Embed extracted images with Obsidian embeds:

```markdown
![[_asset/pdf-extracts/example/example-p001-01.png]]
```

If screenshot rendering fails, if fallback image extraction fails, or if the extracted image is incomplete, do not pretend the figure was preserved. Instead, write a caption-only overview note and record the limitation in Processing notes.

For each important figure or table, extract:

* figure or table number;
* caption summary;
* what it shows;
* why it matters;
* page number, if available;
* any uncertainty in interpretation.

Use this Chinese output format for the selected overview figure:

```markdown
## 图像摘录

### {{Graphical abstract / Figure N / Overview figure}}. {{中文图名或原始图名}}

![[{{obsidian_image_path}}]]

- 作用：{{这张总览图在全文中承担什么作用，例如任务设计入口图、方法架构总览、主结果总览。}}
- 重要性：{{为什么它是理解全文的入口。}}
- 对应方法/结果：{{它对应正文中的哪些方法、实验、模型组件或结果。}}
- 注意事项：{{不能从图中直接推断什么；截图或裁剪是否完整；页码或 caption 是否可靠。}}
```

Also keep a compact table for important figures and tables only when useful, but do not duplicate the same content as `图像摘录`:

```markdown
## 重要图表

| 图表 | 展示内容 | 为什么重要 | 页码 |
|---|---|---|---|
| Overview figure | ... | ... | p. 3 |
| Table 1 | ... | ... | p. 5 |
```

Do not infer exact numerical values from unclear plots.

If a figure is image-only or not readable from extracted text, state that explicitly.

### 5.1 Summarize article significance

For literature notes, include a Chinese `## 文章意义` section. Prefer these subsections:

```markdown
## 文章意义

### 对领域的意义

{{这篇文章为所在领域解决了什么空缺，或提供了什么新入口。}}

### 对理论的意义

{{它支持、挑战或细化了哪些理论观点。}}

### 对方法的意义

{{它提供了哪些可复用的方法组合、实验设计、模型架构、指标或分析框架。}}

### 对我的研究方向的启发

{{把论文和用户可能关心的研究方向连接起来，提出可迁移的思路。}}

### 局限性

{{避免过度解读；列出数据、方法、样本、模型或图像抽取限制。}}
```

Ground this section in the paper. Add page references where available. If the connection to the user's research direction is an inference, say so explicitly.

### 6. Produce Obsidian-compatible Markdown

The output Markdown must include:

* YAML frontmatter;
* stable heading hierarchy;
* Obsidian tags;
* useful wikilinks;
* page-level evidence;
* callouts where helpful;
* TODO items for unresolved questions;
* clean Markdown syntax that can be opened directly in Obsidian.

Use wikilinks only for reusable concepts likely to recur in the user's vault.

Good examples:

```markdown
[[hypoglycemia]]
[[astrocyte]]
[[glycogen metabolism]]
[[spiking neural network]]
[[visual language model]]
```

Bad examples:

```markdown
[[result]]
[[method]]
[[important]]
[[paper]]
```

Do not over-link ordinary words.

## Default Markdown frontmatter

Use this frontmatter format:

```yaml
---
title: ""
source_type: ""
authors: []
year:
doi:
pdf_path: ""
note_path: ""
created: ""
status: "processed"
reading_mode: ""
tags:
  - pdf-note
aliases: []
---
```

Fill fields only when supported by the PDF or user input.

If metadata is unknown, use:

```yaml
unknown
```

Do not invent missing metadata.

## Research paper note template

Use this structure for academic papers.

```markdown
---
title: "{{title}}"
source_type: "paper"
authors:
  - "{{author}}"
year: {{year}}
doi: "{{doi_or_unknown}}"
pdf_path: "{{pdf_path}}"
note_path: "{{note_path}}"
created: "{{date}}"
status: "processed"
reading_mode: "literature"
tags:
  - pdf-note
  - literature-note
aliases:
  - "{{short_title}}"
---

# {{title}}

> [!summary]
> {{one_paragraph_summary}}

## 1. One-sentence summary

{{one_sentence_summary}}

## 2. Why this paper matters

- {{reason_1}}
- {{reason_2}}
- {{reason_3}}

## 3. Research question

{{research_question}}

## 4. Background

{{background_summary}}

## 5. Hypothesis or main argument

{{hypothesis_or_main_argument}}

## 6. Methods

### 6.1 Study design

{{study_design}}

### 6.2 Data / samples / materials

{{data_samples_materials}}

### 6.3 Key methods

{{key_methods}}

### 6.4 Analysis strategy

{{analysis_strategy}}

## 7. Key results

| Result | Evidence | Page |
|---|---|---|
| {{result_1}} | {{evidence_1}} | {{page}} |
| {{result_2}} | {{evidence_2}} | {{page}} |

## 8. Important figures and tables

| Item | What it shows | Why it matters | Page |
|---|---|---|---|
| {{figure_or_table}} | {{summary}} | {{importance}} | {{page}} |

## 9. Interpretation

### Author interpretation

{{author_interpretation}}

### My interpretation

{{assistant_or_user_oriented_interpretation}}

### Uncertainty

{{uncertainty}}

## 10. Limitations

- {{limitation_1}}
- {{limitation_2}}
- {{limitation_3}}

## 11. Relationship to my research

- How this paper connects to my current work:
  - {{connection}}
- Methods I may reuse:
  - {{method}}
- Concepts worth linking:
  - [[{{concept_1}}]]
  - [[{{concept_2}}]]
- Possible citation value:
  - {{citation_value}}
- Limitations before citing:
  - {{citation_caution}}

## 12. Reusable concepts

- [[{{concept_1}}]]: {{brief_explanation}}
- [[{{concept_2}}]]: {{brief_explanation}}
- [[{{concept_3}}]]: {{brief_explanation}}

## 13. Questions to follow up

- [ ] {{question_1}}
- [ ] {{question_2}}
- [ ] {{question_3}}

## 14. Page-level evidence

| Topic | Summary | Page |
|---|---|---|
| Background | {{summary}} | {{page}} |
| Method | {{summary}} | {{page}} |
| Key result | {{summary}} | {{page}} |
| Limitation | {{summary}} | {{page}} |

## 15. Citation / Reference

{{citation_or_reference}}

## 16. Processing notes

- PDF extraction quality: {{good / partial / poor}}
- Page numbers reliable: {{yes / no / uncertain}}
- Missing metadata: {{missing_metadata}}
- Notes created from: `{{pdf_path}}`
```

## Book chapter or textbook note template

Use this structure for book chapters, textbook sections, and long educational PDFs.

```markdown
---
title: "{{title}}"
source_type: "book-chapter"
authors:
  - "{{author}}"
year: {{year}}
doi: "{{doi_or_unknown}}"
pdf_path: "{{pdf_path}}"
note_path: "{{note_path}}"
created: "{{date}}"
status: "processed"
reading_mode: "deep"
tags:
  - pdf-note
  - book-note
aliases:
  - "{{short_title}}"
---

# {{title}}

> [!summary]
> {{chapter_summary}}

## 1. Chapter overview

{{chapter_overview}}

## 2. Core concepts

| Concept | Explanation | Page |
|---|---|---|
| [[{{concept_1}}]] | {{explanation}} | {{page}} |
| [[{{concept_2}}]] | {{explanation}} | {{page}} |

## 3. Key mechanisms

### 3.1 {{mechanism_name}}

{{mechanism_explanation}}

Evidence: {{page_reference}}

### 3.2 {{mechanism_name}}

{{mechanism_explanation}}

Evidence: {{page_reference}}

## 4. Important diagrams or tables

| Item | What it shows | Why it matters | Page |
|---|---|---|---|
| {{figure_or_table}} | {{summary}} | {{importance}} | {{page}} |

## 5. Common misunderstandings

- {{misunderstanding_1}}
- {{misunderstanding_2}}
- {{misunderstanding_3}}

## 6. Exam-style questions

### Short-answer questions

1. {{question}}
2. {{question}}
3. {{question}}

### Mechanism questions

1. {{question}}
2. {{question}}

### Comparison questions

1. {{question}}
2. {{question}}

## 7. My notes

- {{note_1}}
- {{note_2}}

## 8. Page-level evidence

| Topic | Summary | Page |
|---|---|---|
| {{topic}} | {{summary}} | {{page}} |

## 9. Processing notes

- PDF extraction quality: {{good / partial / poor}}
- Page numbers reliable: {{yes / no / uncertain}}
- Missing metadata: {{missing_metadata}}
- Notes created from: `{{pdf_path}}`
```

## Course material note template

Use this structure for lecture slides, course PDFs, and exam review documents.

```markdown
---
title: "{{title}}"
source_type: "course-material"
authors:
  - "{{author_or_instructor}}"
year: {{year}}
doi: "unknown"
pdf_path: "{{pdf_path}}"
note_path: "{{note_path}}"
created: "{{date}}"
status: "processed"
reading_mode: "exam"
tags:
  - pdf-note
  - course-note
aliases:
  - "{{short_title}}"
---

# {{title}}

> [!summary]
> {{course_material_summary}}

## 1. Core topic

{{core_topic}}

## 2. Learning objectives

- {{objective_1}}
- {{objective_2}}
- {{objective_3}}

## 3. Key concepts

| Concept | Definition | Page / Slide |
|---|---|---|
| [[{{concept_1}}]] | {{definition}} | {{page_or_slide}} |
| [[{{concept_2}}]] | {{definition}} | {{page_or_slide}} |

## 4. Mechanisms and processes

### 4.1 {{mechanism}}

{{mechanism_explanation}}

### 4.2 {{mechanism}}

{{mechanism_explanation}}

## 5. Comparison tables

| Item A | Item B | Key difference |
|---|---|---|
| {{A}} | {{B}} | {{difference}} |

## 6. Likely exam questions

1. {{question}}
2. {{question}}
3. {{question}}

## 7. High-yield summary

- {{point_1}}
- {{point_2}}
- {{point_3}}

## 8. Things I should review again

- [ ] {{review_item_1}}
- [ ] {{review_item_2}}
- [ ] {{review_item_3}}

## 9. Page-level evidence

| Topic | Summary | Page / Slide |
|---|---|---|
| {{topic}} | {{summary}} | {{page_or_slide}} |

## 10. Processing notes

- PDF extraction quality: {{good / partial / poor}}
- Page numbers reliable: {{yes / no / uncertain}}
- Missing metadata: {{missing_metadata}}
- Notes created from: `{{pdf_path}}`
```

## Implementation note template

Use this structure for method-heavy papers, algorithm papers, computational workflows, or reproducibility-oriented documents.

````markdown
---
title: "{{title}}"
source_type: "method-paper"
authors:
  - "{{author}}"
year: {{year}}
doi: "{{doi_or_unknown}}"
pdf_path: "{{pdf_path}}"
note_path: "{{note_path}}"
created: "{{date}}"
status: "processed"
reading_mode: "implementation"
tags:
  - pdf-note
  - method-note
aliases:
  - "{{short_title}}"
---

# {{title}}

> [!summary]
> {{method_summary}}

## 1. Problem addressed

{{problem}}

## 2. Core idea

{{core_idea}}

## 3. Inputs and outputs

| Type | Description |
|---|---|
| Input | {{input_description}} |
| Output | {{output_description}} |

## 4. Pipeline

1. {{step_1}}
2. {{step_2}}
3. {{step_3}}
4. {{step_4}}

## 5. Algorithm details

{{algorithm_details}}

## 6. Parameters and settings

| Parameter | Meaning | Value / Range | Page |
|---|---|---|---|
| {{parameter}} | {{meaning}} | {{value}} | {{page}} |

## 7. Datasets or materials

{{datasets_or_materials}}

## 8. Evaluation metrics

| Metric | Meaning | Page |
|---|---|---|
| {{metric}} | {{meaning}} | {{page}} |

## 9. Reproducibility risks

- {{risk_1}}
- {{risk_2}}
- {{risk_3}}

## 10. Possible implementation plan

```text
{{pseudocode_or_pipeline}}
````

## 11. Relationship to my work

* Potential use:

  * {{use}}
* Required adaptations:

  * {{adaptation}}
* Risks:

  * {{risk}}

## 12. Page-level evidence

| Topic      | Summary     | Page     |
| ---------- | ----------- | -------- |
| Method     | {{summary}} | {{page}} |
| Parameter  | {{summary}} | {{page}} |
| Evaluation | {{summary}} | {{page}} |

## 13. Processing notes

* PDF extraction quality: {{good / partial / poor}}
* Page numbers reliable: {{yes / no / uncertain}}
* Missing metadata: {{missing_metadata}}
* Notes created from: `{{pdf_path}}`

````

## Quality control checklist

Before finalizing the Markdown note, check:

- Did I triage the PDF before summarizing?
- Did I identify the document type?
- Did I avoid inventing missing metadata?
- Did I distinguish author claims from my interpretation?
- Did I include page-level evidence for major claims when possible?
- Did I mark uncertain information as uncertain?
- Did I preserve important figures and tables?
- Did I identify the paper's single main overview figure instead of automatically choosing the first image or Figure 1?
- Did I try to screenshot the rendered PDF page for the overview figure before falling back to embedded image extraction?
- Did I include a `图像摘录` section with the overview image embed or an explicit screenshot/extraction limitation?
- Did I include a Chinese `文章意义` section with field, theory, method, user-research inspiration, and limitation angles?
- Did I avoid over-linking ordinary words?
- Is the Markdown valid?
- Is the note readable in Obsidian?
- Did I save the note inside the vault?
- Did I preserve the original PDF without modification?
- Did I avoid overwriting existing Markdown notes?

## Final response format

When finished, respond with:

1. the created Markdown note path;
2. the source PDF path;
3. the selected reading mode;
4. a brief summary of what was extracted;
5. any extraction limitations;
6. suggested next steps.

Example final response:

```text
Created the Obsidian note here:

D:\Obsidian\MyVault\Literature Notes\2024 - Smith - Astrocyte Glycogen.md

Source PDF:
C:\Users\Username\Downloads\paper.pdf

Mode:
literature

Extraction notes:
The PDF was text-based and page numbers appeared reliable. Figures were identified from captions, but visual details were not fully extracted.

Suggested next step:
Review the Page-level evidence section before citing this paper.
````

## Hard rules

Do not:

* summarize before PDF triage;
* assume the PDF is inside the Obsidian vault;
* assume the vault path from the PDF path;
* invent missing metadata;
* invent page numbers;
* invent claims not supported by the document;
* invent sample sizes, methods, statistics, or conclusions;
* infer exact numerical values from unclear figures;
* produce only a paragraph summary when the user asks for Obsidian notes;
* overuse wikilinks;
* modify, move, rename, or delete the source PDF;
* overwrite an existing Markdown note unless explicitly requested;
* hide extraction failures;
* claim page-level evidence exists when page resolution failed;
* claim the note was saved if file creation failed.

## Optional companion files

This skill may use optional companion files if they exist.

Recommended files:

```text
references/local-paths.md
references/obsidian-format.md
references/reading-modes.md
references/hallucination-control.md
scripts/create_obsidian_note.py
scripts/extract_overview_figure.py
scripts/extract_pdf_images.py
scripts/extract_pdf_text.py
scripts/sanitize_filename.py
```

If these files do not exist, continue using the rules in this `SKILL.md`.

## Recommended local-paths.md format

If the user wants a default Obsidian vault path, create:

```text
references/local-paths.md
```

Recommended content:

````markdown
# Local path defaults

## Default Obsidian vault

```text
D:\Obsidian\MyVault
````

## Default note folders

For research papers:

```text
Literature Notes
```

For textbook chapters or course materials:

```text
Course Notes
```

For technical reports:

```text
Reading Notes
```

For methods and protocols:

```text
Method Notes
```

## Path rules

* The source PDF may be outside the vault.
* Save generated Markdown notes inside the vault.
* Do not move or modify the original PDF.
* Do not overwrite existing notes.

````

## Recommended usage prompts

Use this skill with explicit paths.

### Research paper

```text
Use $pdf-to-obsidian-notes.

Task:
Read the PDF below and create an Obsidian-compatible Markdown literature note.

PDF path:
C:\Users\Username\Downloads\paper.pdf

Obsidian vault:
D:\Obsidian\MyVault

Output folder:
Literature Notes

Mode:
literature

Requirements:
- Save the result as a .md file.
- Include YAML frontmatter.
- Include page-level evidence when available.
- Do not move or modify the original PDF.
- Do not overwrite existing notes.
````

### Course material

```text
Use $pdf-to-obsidian-notes.

PDF path:
C:\Users\Username\Desktop\Biochemistry_Lecture_10.pdf

Obsidian vault:
D:\Obsidian\MyVault

Output folder:
Course Notes\Biochemistry II

Mode:
exam

Requirements:
- Create an Obsidian Markdown study note.
- Focus on mechanisms, definitions, comparison tables, likely exam questions, and page-level evidence.
- Save the result as a .md file.
```

### Method paper

```text
Use $pdf-to-obsidian-notes.

PDF path:
C:\Users\Username\Downloads\method_paper.pdf

Obsidian vault:
D:\Obsidian\MyVault

Output folder:
Method Notes

Mode:
implementation

Requirements:
- Extract the algorithm pipeline.
- Identify inputs, outputs, parameters, datasets, metrics, and reproducibility risks.
- Save the result as a .md file.
```

