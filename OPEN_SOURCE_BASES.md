# Open-source bases worth using

## Recommended order

### Docling
Best default base for a clean, reusable starter.

Use when:
- you want a general-purpose parser foundation
- you want cleaner licensing
- you want to move fast without building OCR from scratch

### CocoIndex patient intake extraction
Best example repo when you want something close to this exact use case.

Use when:
- you want to study an intake-specific extraction flow
- you are comfortable adapting someone else’s pipeline

Do not assume it solves reviewer UX or reconciliation logic.

### Chandra
Best parser candidate when ugly forms are the real problem.

Use when:
- forms are messy
- checkboxes matter
- handwriting matters
- visual wow matters in demos

Tradeoff:
- more complexity than Docling
- still not a full healthcare workflow

## Practical conclusion

Use **Docling** as the default catalogue foundation.
Use **Chandra** when OCR/form complexity becomes the bottleneck.
Borrow ideas from **CocoIndex** for intake-specific extraction patterns.
Build your actual differentiation in:
- schema design
- normalization
- confidence/evidence logic
- reviewer workflow
- note draft and downstream mapping
