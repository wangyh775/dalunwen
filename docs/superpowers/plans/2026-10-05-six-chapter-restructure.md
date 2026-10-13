# Six-chapter thesis restructure implementation plan

> **For agentic workers:** Execute inline in this task; preserve existing user files and the seven-chapter source snapshot. The user has approved the six-chapter boundary and requested implementation.

**Goal:** Make the compiled thesis follow the agreed six-chapter outline without presenting unverified chamber or extrusion research as completed results.

**Architecture:** Split current Chapter 2 at its electrical-system section. Reuse the current hot-end chapter as Chapter 4, the integration chapter as Chapter 5, and the conclusion as Chapter 6. Preserve old chamber and extrusion chapters in a recoverable temporary snapshot, then align the introduction, abstracts, cross-references, and chapter summaries.

**Tech Stack:** XeLaTeX, `latexmk`, Python binary file I/O, BibLaTeX.

---

### Task 1: Preserve and map

- [x] Confirm `git status` and create the project-required backup commit for current Chapter 2 changes.
- [x] Record the exact source files, chapter labels, and cross-references before editing.
- [x] Preserve copies of old chapters in `temp/` before replacing chapter numbers.

### Task 2: Reassign chapter bodies

- [x] Make Chapter 2 contain the general scheme, machine structure, chamber heating structure, and insulation only.
- [x] Make Chapter 3 contain electrical hardware, distributed control, firmware, and software adaptation.
- [x] Make Chapter 4 contain the hot-end thermal model and temperature-control work, excluding chamber results.
- [x] Make Chapter 5 an evidence-bounded whole-machine test and print-validation chapter outline.
- [x] Make Chapter 6 the conclusion and remove Chapter 7 from `main.tex` inputs.

### Task 3: Align claims and navigation

- [x] Update Chinese and English abstracts, Chapter 1 research contributions and structure, chapter summaries, and hard-coded chapter references.
- [x] Remove force-flow dual-loop, extrusion LUT, and fully verified chamber-control claims where the retained manuscript cannot substantiate them.
- [x] Keep existing citation keys and artwork paths intact unless a reference becomes invalid.

### Task 4: Verify

- [x] Run citation-key verification.
- [x] Compile via `latexmk -xelatex main.tex` from `latex/`, inspect `build/main.log`, and check source-directory cleanliness.
- [x] Review `git diff` and final chapter count, documenting any deliberately unfinished experiments.
