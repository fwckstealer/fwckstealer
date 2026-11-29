
import json
import os
import urllib.request
from pathlib import Path
from collections import defaultdict

GITHUB_USERNAME = "fwckstealer"
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

COLORS = {
    "Python": "#3572A5",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "Java": "#b07219",
    "C": "#555555",
    "C++": "#f34b7d",
    "C#": "#178600",
    "PHP": "#4F5D95",
    "Go": "#00ADD8",
    "Rust": "#dea584",
    "Ruby": "#701516",
    "Shell": "#89e051",
}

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
    total = sum(languages.values())

    if total == 0:
        raise ValueError("Nenhuma linguagem encontrada.")

    sorted_languages = sorted(
        languages.items(),
        key=lambda item: item[1],
        reverse=True
    )[:8]

    width = 500
    height = 100 + len(sorted_languages) * 38

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" rx="12" fill="#0d1117"/>',
        '<text x="20" y="30" fill="#ffffff" '
        'font-size="18" font-weight="bold">'
        'Most Used Languages</text>'
    ]

    y = 55

    for language, amount in sorted_languages:
        percentage = amount / total * 100
        color = COLORS.get(language, "#8b949e")
        bar_width = percentage * 4.2

        svg.append(
            f'<text x="20" y="{y + 12}" fill="#c9d1d9" '
            f'font-size="12">{language}</text>'
        )

        svg.append(
            f'<rect x="20" y="{y + 18}" width="420" height="8" '
            f'rx="4" fill="#30363d"/>'
        )

        svg.append(
            f'<rect x="20" y="{y + 18}" width="{bar_width:.2f}" '
            f'height="8" rx="4" fill="{color}"/>'
        )

        svg.append(
            f'<text x="450" y="{y + 12}" fill="#c9d1d9" '
            f'font-size="12" text-anchor="end">'
            f'{percentage:.1f}%</text>'
        )

        y += 38

    svg.append("</svg>")

    output = (
        Path(__file__).resolve().parent.parent
        / "assets"
        / "languages.svg"
    )

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(svg), encoding="utf-8")

    print(f"SVG gerado com sucesso: {output}")

if __name__ == "__main__":
    languages = get_languages()
    generate_svg(languages)
