# Ben Mazzarol

![Ben Mazzarol monogram](images/monogram.svg)

I build small .NET libraries and tools that solve problems I ran into.
Each project below is its own repository, documented with
[docfx](https://dotnet.github.io/docfx/) and published to GitHub Pages on this
domain.

They share the same conventions: one idea per project, a short getting-started
page, worked examples, and an API reference generated from the source.

## Projects

- ![Bunsen Burner icon](images/fire-icon.png) **[Bunsen Burner](https://bmazzarol.github.io/Bunsen-Burner/)** — a test DSL that makes arrange-act-assert a composable pipeline and disposes what the arrange and act stages create.
- ![Cutout icon](images/scissors-icon.png) **[Cutout](https://bmazzarol.github.io/Cutout/)** — source-generated templating for .NET: emit correctly indented code from a source generator without building strings by hand.
- ![Eon icon](images/schedule-icon.png) **[Eon](https://bmazzarol.github.io/Eon/)** — a `Schedule` type for C# that encodes "run this every 15 minutes" as data you can test.
- ![Http BuildR icon](images/construction-icon.png) **[Http BuildR](https://bmazzarol.github.io/Http-BuildR/)** — request and response builders built on `System.Net.Http` alone, with no wrapper types.
- ![Icicle icon](images/icicles-icon.png) **[Icicle](https://bmazzarol.github.io/Icicle/)** — structured concurrency for C#: a group of related tasks behaves as one unit of work.
- ![Tuxedo icon](images/jacket-icon.png) **[Tuxedo](https://bmazzarol.github.io/Tuxedo/)** — a source generator that turns predicates into refined types, with no runtime dependency.
- ![Pasted icon](images/glue-icon.png) **[Pasted](https://bmazzarol.github.io/Pasted/)** — embed text files (HTML, CSS, JavaScript) into C# source at compile time.
- ![Polyglot Notebook icon](images/notebook-icon.png) **[Polyglot Notebook docfx Plugin](https://bmazzarol.github.io/Polyglot.Notebook.Docfx.Plugin/)** — turn Polyglot notebook cells into docfx pages, so examples stay executable.
- ![docfx result snippets icon](images/downloadable-logo.png) **[docfx result snippets](https://bmazzarol.github.io/docfx.result-snippets/)** — show the executed output of a snippet inside a docfx page, with a downloadable copy.
- ![Quacker icon](images/duck-icon.png) **[Quacker](https://bmazzarol.github.io/Quacker/)** — compile-time duck typing for C#: call a member on a type you do not have yet.
- ![Augur icon](images/augur-icon.png) **[Augur](https://bmazzarol.github.io/Augur/)** — run a method at compile time and ship the frozen result, with every call site replaced by a C# 12 interceptor.

## Writing documentation

- [Documentation style guide](articles/documentation-style-guide.md) — the voice, structure and checks every page is held to.
- [The theme](articles/theme.md) — how the sites are styled, and how a change is previewed before it ships.
- [Shared CI](articles/shared-ci.md) — how the workflows, hooks and docfx settings are kept identical in every repository.

## Elsewhere

- [GitHub](https://github.com/bmazzarol)
- [NuGet](https://www.nuget.org/packages?q=bmazzarol)
- [SonarCloud](https://sonarcloud.io/organizations/bmazzarol)
