# Process

Version 0.1, 09 Dec 2026. How a top design system is run (Material, Carbon, Polaris, Atlassian, Primer), sized for one site.

## Principles of the process
1. **One source of truth.** The code in `foundations/` and `components/` is the design system. Docs are generated from it. There is no second copy.
2. **Design system first, pages after.** A page cannot use a component that is not finished.
3. **Pull, not guess.** Components are built when a page in the plan needs them, so nothing is built blind and nothing is built twice.
4. **Every change goes through the system.** A page that needs something new stops; the component is added, documented and released; the page continues.
5. **Gates, not memory.** Rules are enforced by the build.

## Lifecycle of a component
Inventory, Design, Build, Test, Document, Release. A component is *done* only when every item below is true.

### Definition of done (component)
- [ ] **Overview:** what it is and when to use it (and when not to).
- [ ] **Anatomy:** labelled parts.
- [ ] **Variants and sizes:** each named, each used by at least one planned page.
- [ ] **State matrix:** default, hover, focus-visible, pressed, disabled, loading, error, selected where they apply.
- [ ] **Spec:** every measurement and colour is a token. 4px grid. No raw values.
- [ ] **Themes:** light and dark both pass contrast (4.5:1 text, 3:1 UI).
- [ ] **Responsive:** behaviour at phone (390px) and web (1280px) is specified and checked.
- [ ] **Accessibility:** keyboard operation, focus order, roles and labels, 44px touch targets (24px minimum), reduced motion.
- [ ] **Content guidance:** label length, number format, empty and error text.
- [ ] **Do and don't:** at least three each, with pictures.
- [ ] **Code:** markup, classes, and any script contract.
- [ ] **Real data demo:** shown with real values, not placeholder text.
- [ ] **Screenshot baseline:** light and dark, phone and web, every variant and state.
- [ ] **Status and version:** `stable`, `beta` or `deprecated`, plus the version it shipped in.
- [ ] **Gates pass:** tokens, grid, contrast, class check, accessibility.

### Definition of done (pattern)
Built only from finished components, no new CSS except layout spacing from tokens. Documented with markup, data shape it expects, and screenshots at both widths and both themes.

### Definition of done (page)
Built only from patterns. Content parity and SEO parity with the reference spec. Zero page-only classes. Screenshots at both widths and both themes. Interactions tested.

## Versioning and change control
- Semantic versions: major (breaking change to markup or tokens), minor (new component or variant), patch (fix).
- `CHANGELOG.md` entry for every release, with date and time (IST).
- Deprecated items stay for one minor version with a replacement named.
- Who decides: the owner approves direction and new components; every change is reviewed against the definition of done.

## Batches
Components are built in batches of about five, in the order the pages need them. A batch ends with a release; the next batch starts after.

1. Actions and inputs. 2. Data display. 3. Navigation. 4. Feedback and overlays. 5. Patterns. 6. Pages.

## Gates (run on every build)
Token and contrast check, 4px grid lint, no raw values, no `!important`, unknown-class check, page-only-class check (must be zero here), accessibility (axe), screenshot comparison.

### Gate status (09 Dec 2026)
| Gate | Status |
|---|---|
| Tokens and contrast, 4px grid, no raw values, no `!important` | running |
| Markup: unknown classes, icon-only buttons need a label, inline style = custom properties only | running |
| Pages and system in sync (`ds_check`, 0.20.0): pages use only ds- and state classes; every class and `data-ds-*` hook a page uses is shown in a demo and every hook is named in a spec; no CSS class without a page, demo, script or docs use. For now the pages are the reference: fix a failure by updating the demo or spec to match the page | running |
| Size budget: gzipped CSS under 35 KB | running |
| Every data block shows an update time; no sample numbers on a live page | pending: needs pages |
| Page weight and fast load on 4G (budget to be set by measuring the first page) | pending: needs pages |
| Text contrast audit in a real browser (`tools/audit.py`), light and dark | running (interim; part of the build when Chrome is present) |
| Tap targets at phone width: every control has a 44px hit area (labelled controls in a row: 44 high, 24 wide minimum). Inline text links exempt | running (in `tools/audit.py`) |
| Accessibility (axe, zero violations): roles, names, focus order | pending: needs Node; not available here yet |
| Screenshot comparison | pending |
