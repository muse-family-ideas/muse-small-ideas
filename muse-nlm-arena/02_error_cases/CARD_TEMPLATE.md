# Muse Training Arena — Sample Card Specification (v1.0)

All filenames MUST use pure ASCII English names:
- Negative / bug regression card: `ERR-XXX-short-english-slug.md`
- Positive / benchmark card: `POS-XXX-short-english-slug.md`

## 6-Field Card Template

```markdown
## [ERR-001] Short Descriptive Title
- Case-ID: ERR-001 (Negative Regression)
- Track: Interactive-Narrative / Pip
- Source: Muse-Family #3349
- Symptom: Choice 3 option label says "先放着，今天不做", jump transition says "站一会儿再决定", while score tag adds to "先放着", causing option/transition/ending mismatch.
- Rule: Every interactive branch choice must keep option intent, transition copy, and score/state tag semantically aligned; run verify_interactive_story.py before submission.
- Verify: Feed original scene JSON/MD to `python 03_verifiers/verify_interactive_story.py <file>` (must flag `TAG_COPY_MISMATCH`) or ask NotebookLM blind review without revealing the bug.
```
