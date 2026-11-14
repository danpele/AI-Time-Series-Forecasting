# Web lectures (AITS): how to write the course text of chapter N and build and check its page

Every AITS chapter 1–14 gets a web lecture, generated from its lecture deck: `web/chN.html` (from
`EN/Courses/chapterN_<slug>.tex`; exact names: `python3 latex/aits_chapters.py`). The course is English only: one page per
chapter, one text file, no language switch. Without course text, the page shows the slides converted to HTML. The prose you
write goes in `latex/web_text/chN.md`; the builder puts it before each frame's own content, which then moves into a compact
"In brief" box. The chapter rules of `tools/HOUSE_RULES.md` apply to the page as well.

Finished examples of the target quality (same builder; read, never edit):
`/Users/danpele/Documents/2026 MFM/MFM/latex/web_text/ch4_en.md` (rendered in `MFM/web/ch4.html`) and the TSA chapters in
`/Users/danpele/Documents/Teaching/TSA - Serii de timp/repo/latex/web_text/chN_en.md` (rendered in `TSA/web/chN.html`).

## Files
- `latex/build_web_lecture.py`: the builder (its docstring is the format reference).
- `latex/refresh_web_text_keys.py`: after a deck change that needs no new prose, updates `{h=…}` and renames keys.
- `latex/check_web_page.sh`: headless check of a page.
- `web/web.css`, `web/web.js`: layout and behaviour; `web/slides/` (fallback slide images), `web/img/` (charts converted from PDF).
- `web/chN_log.txt`: build log (fallback frames, text out of date, text without a matching frame, unused keys).
- The chapter → deck map is `latex/aits_chapters.py` (`paths(n)['lecture']`), the same file the site links in
  `assets/course-data.js`. A spec `latex/build_interactive_chN.py` with `TEX` overrides it.
- Chapter 0 is the pipeline smoke test (see "Smoke test" below); its output is git-ignored.

## Commands (from the repository root)
```
python3 latex/aits_build.py compile N                # the deck must be compiled (.pdf and .nav) before the web build
python3 latex/build_web_lecture.py N                 # builds web/chN.html, prints the report, writes web/chN_log.txt
python3 latex/build_web_lecture.py all               # every chapter 1–14 whose deck exists
python3 latex/build_web_lecture.py N --hashes        # prints "section: # <title>" and "p. 12: ## <frame key> {h=<hash>}": copy these headings
python3 latex/build_web_lecture.py N --keys          # prints the citation keys (@Key) of the chapter's bibliography
python3 latex/refresh_web_text_keys.py N             # after deck edits: refresh hashes / renamed keys in chN.md
```
Check (server on port 8797; 8765 is the MFM server, 8791 the TSA server):
```
python3 -m http.server 8797                          # from the repository root, in the background
cd web && ../latex/check_web_page.sh chN.html        # 1440 px
../latex/check_web_page.sh chN.html 390              # phone width
```
It must print `[]` (no JS errors), `mj=done`, `merror=0`, `w=1440/1440` (or `390/390`) and an empty `wide=`. Run the checks
one after the other; parallel runs give false widths. Then look at the page yourself (headless Chrome screenshots of the
frames you wrote, at 1440 and 390 px; with `html { scroll-behavior: smooth }` scroll with `{behavior: 'instant'}`).

## Format of `latex/web_text/chN.md`
```
## @intro                                 (optional, before the first #) chapter opener after the title frame
@epigraph <Key> [| <title>]               verbatim quotation (lines starting with >) from a work of the chapter's bibliography
> quotation
@portrait <file> | <name> | <credit> | <URL>   (optional) portrait left of the epigraph; file under photos/
@text
2–3 paragraphs: why the chapter's question matters
@chart <anchor or chart base name>        opening chart (a live block's anchor, or the base name of an image in charts/)
caption lines
@goals
- what the reader will be able to do (derive / estimate / evaluate / compare / interpret …)
@plan
- <section title exactly as in the deck> | <one-line description>

# <section title>                         text up to the first ## is the section introduction
## <frame key> {h=<hash>}                 text of that frame (2–3 paragraphs)
@after                                    (optional) paragraphs below go after the live block of the frame
## @end                                   synthesis paragraph(s) of the current section, after its last frame
```
- Section titles (`#`) and frame keys (`##`) must be the plain text the builder prints with `--hashes`. A repeated frame title gets
  ` #2`, ` #3`. The first (title) frame has key `p1`: leave it without text.
- Paragraphs are separated by blank lines. `$…$` inline math, `$$…$$` display (MathJax; the deck macros `\E`, `\Var`,
  `\Cov`, `\Corr`, `\bY`, `\bX`, `\bSigma`, … work). `[text](url)` links, `**bold**`, `*italic*`. `<!-- … -->` comments.
- Numbered equations: a paragraph `$$ … $$ {#eq:label}` gets the number (N.k); `@eq:label` in the text prints "(N.k)".
- Citations: `@Key` → "Box and Jenkins (1970)"; `[@Key]` → "(Box and Jenkins, 1970)"; `[@Key1; @Key2]`; `[[refX]]` (the deck
  macro) = `@Key`. Keys: `--keys` (surnames + year, without "and", e.g. `@HyndmanEtAl2008`, `@PetropoulosEtAl2022`). Only works
  of the chapter's own bibliography (the deck's "References" section); an unknown key stops the build. The page ends with the
  list of works.
- The hash `{h=…}` records which version of the frame the text was written for; after a deck change the log says
  "text out of date": re-read the frame, adjust the text if needed, then `refresh_web_text_keys.py N`.
- After building, `web/chN_log.txt` must show no "text without a matching frame/section" and no "text out of date".

## Content rules
- **Textbook prose for every frame**: 2–3 paragraphs that teach the frame's content: definitions, the reasoning behind a
  result, how to read the chart or table, what the numbers mean. The slide content stays in the "In brief" box
  (automatic). Graduate-textbook level (master's and doctoral); do not repeat the bullets as sentences, explain them.
- Frame titles verbatim: the `##` key is the deck title, never reworded. Titles are plain, descriptive noun phrases (they come
  from the deck, which follows the title rules of `tools/HOUSE_RULES.md`).
- No new claims or numbers: every number comes from the slides or the chapter's results (`Quantlets/Ch_NN/chN_numbers.json`,
  CSV tables). Every number says what it is ("the MASE of the seasonal naive forecast over 52 origins is 0.91", never
  "0.91 (52)").
- No AI tone: no slogans, no punchlines, no rhetorical teasers, no "Let's dive in", no promotional intro, no "Not X but Y",
  no colons with a twist.
- No process remarks: never "verified in the Quantlet", "exactly as in the paper", "same numbers as the package", no durations
  or session notes.
- No computation-report tone ("we checked …", "we dropped …", "we ran …"): teach the concepts and the findings, with the
  data as evidence.
- Never write "not examined". If the chapter does not cover something, do not mention it.
- "Not significant" means "not separated from noise by this test", never "equal" or "no effect". A forecaster that is not
  significantly better than a baseline (Diebold–Mariano, model confidence set) is not "as good as" the baseline.
- Vendor benchmark claims (model cards, blog posts) are labelled as such, as on the slides.
- Risk levels: "VaR 1%" (never "VaR 99%"), with VaR_α = −q_α; "ES 2.5%".
- Questions inside the text use the deck's form: "Question for the room" + "Answer", one question each.

## What the converter does with the deck (for reference)
Text, lists, math, links, blocks, theorems, columns, tables (booktabs, `\multicolumn`), images (charts/, photos/, logos/),
code listings of fragile frames (as `<pre>`), `\quantlet`, `\aitsquantlet`, `\quantinar`, `\aitschlink`, `\aitschlinkt`
(links to other chapters' PDFs and to the TSA, ATS and MFM decks), `\aitsapplink` / `\aitsappback` (appendix jumps), `\exlink`,
`\imgcap`, `\imgcredit`, `\aiprompt` are converted. A frame it cannot render faithfully (TikZ, an unknown macro or environment)
is shown as its slide image (logged as "fallback" with the reason); your text still goes above it. The deck's own
bibliography frames are hidden and replaced by the generated list. A link to a private file (a `.tex`, a `*_solutions` file)
makes the frame fall back and is logged: seminar sources are never published; student seminar PDFs may be linked.

## Publishing
When the page is built and checked, add N to `webReady` in `assets/course-data.js` (the "Web page" button appears after the
lecture slides of the chapter card) and bump the `?v=` keys in `index.html`. Only the lecturer decides when a page goes live.

## Smoke test (chapter 0)
```
python3 latex/build_chapter0_smoketest.py && python3 latex/aits_build.py compile 0
python3 latex/build_interactive_ch0.py && python3 latex/build_web_lecture.py 0
```
Builds `web/ch0.html` and `interactive/ch0.html` from `EN/Courses/_smoketest.tex` with one live block, a short course text
(`latex/web_text/ch0.md`, written by `build_interactive_ch0.py`), a numbered equation and a citation. All output is git-ignored.

## Do not
- edit the decks or `build_chapterN.py` (fix a slide through its builder, separately, and report it);
- run any `build_quantlets.py`;
- add buttons or links to the course site (`index.html`, `assets/course-data.js`) unless the lecturer asked for it;
- commit or push unless asked; commits are local, with explicit `git add <paths>`.
