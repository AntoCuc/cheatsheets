# Technical Cheat Sheets

## Overview

A personal, continuously evolving technical knowledge base containing
cheat sheets, quick-reference guides, commands, configuration examples
and practical implementation patterns.

The repository covers software engineering, DevOps, cloud computing,
technical architecture, networking, infrastructure and system
administration.

The documentation is designed for both online and offline consultation,
including within restricted, disconnected and air-gapped environments.

## Purpose

The objectives of this repository are to:

- Maintain a centralised technical knowledge base.
- Provide quick access to commonly used commands and configurations.
- Document reusable engineering and architectural patterns.
- Preserve technical knowledge and practical experience.
- Reduce dependency on external documentation services.
- Support offline consultation in air-gapped environments.
- Promote consistent engineering practices.
- Support continuous learning and professional development.

## Documentation

All documentation is maintained in Markdown, providing a portable,
platform-independent and human-readable format.

Where applicable, individual cheat sheets include:

- Technology overviews.
- Software and API version references.
- Commands and syntax.
- Configuration examples.
- Practical implementation patterns.
- Architecture and workflow diagrams.
- Troubleshooting guidance.
- Security considerations.
- Recommended practices.
- References to official documentation.

Markdown documents represent the authoritative source of information
and can be consulted independently of the generated website.

## HTML Documentation

The repository includes an automated build pipeline that converts
Markdown documentation into a static HTML website.

The website provides:

- Automatically generated documentation index.
- Automatically generated navigation.
- Syntax-highlighted code examples.
- Page-level tables of contents.
- Mermaid architecture and workflow diagrams.
- Portable HTML documentation.
- Minimal runtime dependencies.

New documentation is automatically discovered during the build process,
without requiring manual updates to the homepage or navigation index.

## Build Automation

GitHub Actions is used to generate the HTML documentation automatically
when changes are pushed to the repository.

The build process:

1. Retrieves the repository content.
2. Discovers and prepares Markdown documents.
3. Generates the documentation index.
4. Converts Markdown into HTML.
5. Packages the static website.
6. Publishes the website as a downloadable workflow artifact.

```mermaid
flowchart LR
    A["Markdown Documentation"] --> B["GitHub Repository"]
    B --> C["GitHub Actions"]
    C --> D["Static Site Generator"]
    D --> E["HTML Website"]
    E --> F["Downloadable Artifact"]
    F --> G["Offline Consultation"]
```

Generated HTML files are treated as build artifacts rather than
source-controlled documentation.

## Usage

### Browse Online

Documentation can be browsed directly through the GitHub repository:

https://github.com/AntoCuc/cheatsheets

### Clone the Repository

```bash
git clone https://github.com/AntoCuc/cheatsheets.git
cd cheatsheets
```

### Update a Local Copy

```bash
git pull
```

### Download the HTML Website

1. Navigate to the repository's Actions tab.
2. Select a successful documentation build.
3. Download the generated HTML artifact.
4. Extract the archive.
5. Open `index.html` using a web browser.

No dedicated web server or additional software is required for
standard HTML documentation consultation.

## Offline and Air-Gapped Usage

A primary design objective is to make technical documentation
available without requiring internet connectivity.

The generated website can be transferred to disconnected or
air-gapped systems, subject to applicable security policies
and approved transfer procedures.

The following functionality is intended to be available offline:

- Documentation content.
- Homepage and documentation index.
- Navigation between documents.
- Code examples and syntax highlighting.
- Tables and page-level tables of contents.

Mermaid diagrams use an externally hosted JavaScript library
and therefore require internet connectivity to render.

When connectivity is unavailable, the underlying Mermaid
definitions remain available as text.

External reference links may also require internet connectivity.

The core documentation remains accessible independently of
these optional external resources.

## Design Principles

| Principle | Description |
|---|---|
| Simplicity | Minimal configuration and operational overhead. |
| Portability | Documentation can be transferred between environments. |
| Offline Accessibility | Core documentation remains available without connectivity. |
| Maintainability | Markdown provides a single authoritative source. |
| Automation | HTML generation, indexing and navigation are automated. |
| Extensibility | New documentation requires minimal configuration changes. |
| Platform Independence | Documentation is accessible across operating systems. |
| Transparency | Source documentation and build configuration are version-controlled. |
| Security | Minimise unnecessary dependencies and exclude sensitive information. |

## Documentation Maintenance

This repository is a living technical knowledge base.

Individual documents may be updated to reflect:

- Software and API changes.
- Deprecated commands and functionality.
- Security recommendations.
- Engineering best practices.
- New implementation patterns.
- Practical technical experience.

Version-specific information is maintained within the relevant
documents rather than in this README.

Where appropriate, documentation should identify assumptions,
limitations and version-specific behaviour, and provide references
to authoritative sources.

## Contributing

Contributions, corrections and suggestions are welcome.

Contributions should:

- Use Markdown for documentation.
- Maintain clear and consistent formatting.
- Prefer practical and reproducible examples.
- Use Mermaid for architecture and workflow diagrams where appropriate.
- Identify version-specific behaviour where relevant.
- Avoid unnecessary dependencies.
- Exclude credentials, secrets and sensitive information.
- Respect applicable third-party licences.

## Disclaimer

The information contained in this repository is provided for
educational and technical reference purposes.

Commands, configurations and implementation examples should be
reviewed and validated against the relevant software versions,
operating environments and organisational requirements before use.

Examples are not necessarily complete, tested or production-ready
implementations.

Always consult official vendor documentation where authoritative
or current technical guidance is required.

## Licence

This repository is released under the
[Creative Commons Zero v1.0 Universal (CC0 1.0)](./LICENSE)
public domain dedication.

Third-party technologies, trademarks, software dependencies
and referenced materials remain subject to their respective
rights and licences.

## Author

Maintained by [Antonio Cucchiara](https://github.com/AntoCuc).

---

*Document once. Consult anywhere.*
