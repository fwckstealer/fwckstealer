
import json
import os
import urllib.request
from pathlib import Path
from collections import defaultdict

GITHUB_USERNAME = "fwckstealer"
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

GRAYS = ("#ededed", "#b0b0b0", "#898989", "#737373", "#636363", "#535353", "#454545", "#393939", "#303030")

def github_request(url):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Languages-Generator"
    }

    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    request = urllib.request.Request(url, headers=headers)

    with urllib.request.urlopen(request) as response:
        return json.loads(response.read())


def get_languages():
    if not GITHUB_TOKEN:
        raise RuntimeError("GITHUB_TOKEN nao configurado!")

    languages = defaultdict(int)
    page = 1
    total_repos = 0

    while True:
        url = (
            "https://api.github.com/user/repos"
            f"?visibility=all&per_page=100&page={page}"
        )

        repos = github_request(url)

        if not repos:
            break

        for repo in repos:
            if repo["owner"]["login"].lower() != GITHUB_USERNAME.lower():
                continue

            if repo["fork"] or repo["archived"]:
                continue

            total_repos += 1
            print(f"Analisando: {repo['full_name']}")

            url = (
                f"https://api.github.com/repos/"
                f"{repo['full_name']}/languages"
            )

            repo_languages = github_request(url)

            for language, amount in repo_languages.items():
                languages[language] += amount

        if len(repos) < 100:
            break

        page += 1

    print(f"\nRepositorios analisados: {total_repos}")
    print(f"Linguagens encontradas: {len(languages)}")
    print("Resultado:", dict(languages))

    return dict(languages)


def generate_svg(languages):
    from html import escape

    total = sum(languages.values())
    if total == 0:
        raise ValueError("Nenhuma linguagem encontrada.")

    entries = sorted(languages.items(), key=lambda item: item[1], reverse=True)[:8]
    remaining = total - sum(amount for _, amount in entries)
    if remaining > 0:
        entries.append(("Others", remaining))

    width = 420
    bar_width = 400
    rows = (len(entries) + 2) // 3
    height = 34 + rows * 25
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<style>.name{fill:#a0a0a0}.pct{fill:#a0a0a0}@media(prefers-color-scheme:light){.name{fill:#444444}.pct{fill:#666666}}@media(prefers-color-scheme:dark){.name{fill:#e6e6e6}.pct{fill:#a0a0a0}}</style>',
        '<defs><clipPath id="bar"><rect x="10" y="8" width="400" height="8" rx="4"/></clipPath></defs>',
        '<g clip-path="url(#bar)">'
    ]

    x = 10
    for index, (language, amount) in enumerate(entries):
        color = GRAYS[index]
        segment = bar_width * amount / total
        svg.append(f'<rect x="{x:.4f}" y="8" width="{segment:.4f}" height="8" fill="{color}"/>')
        x += segment

    svg.extend(['</g>', '<g font-family="-apple-system, BlinkMacSystemFont, Segoe UI, Arial, sans-serif" font-size="13">'])
    for index, (language, amount) in enumerate(entries):
        x = 10 + (index % 3) * 137
        y = 39 + (index // 3) * 25
        color = GRAYS[index]
        percentage = amount / total * 100
        svg.append(f'<circle cx="{x + 4}" cy="{y - 4}" r="4" fill="{color}"/>')
        svg.append(f'<text class="name" x="{x + 14}" y="{y}" font-weight="500">{escape(language)}</text>')
        svg.append(f'<text class="pct" x="{x + 125}" y="{y}" text-anchor="end">{percentage:.1f}%</text>')

    svg.extend(['</g>', '</svg>'])
    output = Path(__file__).resolve().parent.parent / "assets" / "languages.svg"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(svg), encoding="utf-8")
    print(f"SVG gerado com sucesso: {output}")

if __name__ == "__main__":
    languages = get_languages()
    generate_svg(languages)
