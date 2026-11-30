from pathlib import Path
from html import escape
from urllib.parse import quote

import markdown


OUTPUT = Path("site")
OUTPUT.mkdir(exist_ok=True)

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">

    <title>{title}</title>

    <style>
        body {{
            font-family: Arial, sans-serif;
            max-width: 1100px;
            margin: 40px auto;
            padding: 0 20px;
            line-height: 1.6;
            color: #24292f;
        }}

        a {{
            color: #0969da;
            text-decoration: none;
        }}

        a:hover {{
            text-decoration: underline;
        }}

        pre {{
            background: #f6f8fa;
            padding: 16px;
            border-radius: 4px;
            overflow-x: auto;
        }}

        code {{
            font-family: Consolas, monospace;
            font-size: 0.9em;
        }}

        table {{
            border-collapse: collapse;
            width: 100%;
        }}

        th, td {{
            border: 1px solid #d0d7de;
            padding: 8px 12px;
            text-align: left;
        }}

        th {{
            background: #f6f8fa;
        }}

        h1, h2 {{
            border-bottom: 1px solid #d0d7de;
            padding-bottom: 8px;
        }}

        nav, footer {{
            margin: 20px 0;
            color: #57606a;
        }}

        img, svg {{
            max-width: 100%;
        }}
    </style>
</head>

<body>

    <nav>
        <a href="index.html">Home</a>
    </nav>

    <main>
        {content}
    </main>

    <hr>

    <footer>
        Technical Cheat Sheets |
        <a href="https://github.com/AntoCuc/cheatsheets">
            Source Repository
        </a>
    </footer>

    <script type="module">
        const blocks = document.querySelectorAll(
            "pre > code.language-mermaid"
        );

        if (blocks.length) {{
            try {{
                const {{ default: mermaid }} = await import(
                    "https://cdn.jsdelivr.net/npm/mermaid@11.4.1/dist/mermaid.esm.min.mjs"
                );

                mermaid.initialize({{
                    startOnLoad: false,
                    securityLevel: "strict"
                }});

                for (const block of blocks) {{
                    const source = block.textContent;

                    try {{
                        const id = "diagram-" +
                            Math.random().toString(36).slice(2);

                        const {{ svg }} = await mermaid.render(
                            id, source
                        );

                        const diagram = document.createElement("div");
                        diagram.innerHTML = svg;

                        block.parentElement.replaceWith(diagram);

                    }} catch (error) {{
                        console.warn("Invalid Mermaid diagram", error);
                    }}
                }}

            }} catch (error) {{
                console.warn("Mermaid unavailable", error);
            }}
        }}
    </script>

</body>
</html>
"""


def get_title(file):
    for line in file.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()

    return file.stem.replace("-", " ").title()


def render_page(title, content, filename):
    html = TEMPLATE.format(
        title=escape(title),
        content=content
    )

    (OUTPUT / filename).write_text(
        html,
        encoding="utf-8"
    )


links = []

for file in sorted(Path(".").glob("*.md")):

    if file.name.lower() in {"readme.md", "index.md"}:
        continue

    title = get_title(file)
    filename = file.with_suffix(".html").name

    content = markdown.markdown(
        file.read_text(encoding="utf-8"),
        extensions=[
            "fenced_code",
            "tables",
            "toc"
        ]
    )

    render_page(title, content, filename)

    links.append(
        f'<li><a href="{quote(filename)}">'
        f'{escape(title)}</a></li>'
    )

    print(f"Generated: {filename}")


index = """
<h1>Technical Cheat Sheets</h1>

<p>
    A portable technical knowledge base for software engineering,
    DevOps, cloud architecture and infrastructure.
</p>

<p>
    Designed for online and offline consultation, including
    air-gapped environments.
</p>

<h2>Documentation</h2>

<ul>
    {}
</ul>

<p>
    Mermaid diagrams require internet connectivity.
    All core documentation is available offline.
</p>
""".format("\n".join(links))


render_page(
    "Technical Cheat Sheets",
    index,
    "index.html"
)

print("Website generated successfully.")
