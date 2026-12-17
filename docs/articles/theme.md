# The Documentation Theme

All docfx sites in this monorepo share one theme. It is deliberately quiet: the
nav is a thin rule, the article is a single column at a comfortable reading
width, and headings and spacing carry the structure instead of colour.

## Where the theme lives

The canonical copy of the theme is in the root repository:

```text
docs/theme/public/main.css   layout, typography, code, tables
docs/theme/public/main.js    nav icon links (GitHub, and home back to the profile site)
```

Each project keeps a local copy under its own docfx template:

```text
<project>.Docs/template/public/main.css
<project>.Docs/template/public/main.js
```

That copy is generated, not hand edited. Changes go in `docs/theme` first, then
get applied to every project with:

```bash
./scripts/ci-sync.sh docs check
./scripts/ci-sync.sh docs apply
```

`apply` copies the theme and merges the shared docfx metadata into each project's
`docfx.json`, then commits in each submodule with a `docs(theme):` message, so a
theme rollout is one reviewable commit per repository.

## Chrome decisions

Shared docfx behaviour lives in `.github/ci/config/docfx-global-metadata.json`
and is merged into each project's `globalMetadata`.

| Element | Decision | Reason |
| --- | --- | --- |
| Breadcrumbs | off | these sites are five to ten pages deep with a linear toc, the trail adds nothing |
| toc filter box | off | filtering a five-item sidebar is pointless, search already exists |
| "In this article" | on, restyled | concept articles are long, a heading list is real help |
| Next/previous article | on | the toc is a learning path, people read it end to end |
| Site search | on | valuable once the API reference is generated |
| Badge shields | removed from doc landing pages | status belongs in the README, not in the article |
| "Edit this page" | kept, restyled | docfx links to the source markdown, which is where a reader should fix a mistake; the theme makes it as quiet as the footer |

## Previewing before it ships

Never push a theme change straight to the project sites. Build the staging site
first and look at it:

```bash
./scripts/docs-preview.sh            # build docs/_site
./scripts/docs-preview.sh --serve    # build and serve on http://localhost:8080
```

The staging site uses the same theme files that will be copied to the projects,
so what you see locally is exactly what will ship.

## What the theme changes

| Area | Behaviour |
| --- | --- |
| Typography | Inter for prose, JetBrains Mono for code, both self-hosted (68 KB of fonts) |
| Article | single column, capped at 70 characters |
| Spacing | an h2 clears 2.25rem above and 1.1rem below; a code block 1.5rem above and 1.75rem below |
| Masthead | the project logo floats beside the intro copy, not on a line of its own |
| Navigation | transparent bar, 1.75rem logo, thin bottom rule |
| Headings | size and weight only, no borders or background |
| Accent | sampled from the project icon by `main.js`: links, toc, focus rings and selection; docfx blue is the fallback when a logo has no colour |
| Code blocks | a tint barely above the page colour, a soft rule top and bottom, sides faded out |
| Tables | hairline rules, muted header text |
| Footer | quiet surface band, links back to the profile site |
| Dark mode | inherits docfx/Bootstrap tokens, no extra work |

## Icons

Project icons are normalised so every logo sits in the same box: transparent
padding is trimmed, the artwork is scaled so its longest side fills a 128x128
canvas, and it is centred with 6px of breathing room. Without this, the glue
stick renders half the size of the notebook and the navbar looks uneven.

Canonical icons live in `docs/theme/images` and `docs apply` copies a project's
navbar logo from that directory into its docs images folder:

```bash
./scripts/normalise-icons.py <png...> -o docs/theme/images
```

Every docs site also needs a favicon for the browser tab. `make-favicon.py`
takes a canonical icon and writes the 16, 32 and 48 pixel ICO, downsampling in
premultiplied space so the thin parts of the art survive at tab size:

```bash
./scripts/make-favicon.py docs/theme/images/duck-icon.png \
  projects/dotnet/Quacker/Quacker.Docs/images/favicon.ico --normalise
```

Design rule: if an element does not help the reader find something or decide
something, remove it.
