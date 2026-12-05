#!/usr/bin/env python3
"""Check this static example, optionally exercising the real build in a temp copy."""

import argparse
from dataclasses import dataclass, field
import hashlib
from html.parser import HTMLParser
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parent
BUILDINGS = {
    "classification": "Naughty/Nice Cottage",
    "inventory": "Toy Warehouse",
    "payload": "Sleigh Weighbridge",
    "routing": "Reindeer Dispatch",
}
HOME_SHA256 = {
    "index.html": "b8556769ed12eee4fbc013a79d73df7872decd9a515ff5f178de1bc9d9e9f6d8",
    "assets/style.css": "83e60d0e2ce5d80146d5a13ba3bd72da09b035a81d158261c06d5d8f50fe6ae2",
    "assets/village.svg": "f46a5c3a896839527b472ad183347ec49deea206323d436c37e93d0fade386cb",
}
GAME_SHA256 = "dfef384018f4011d88559df0b2aad4fbd9dcedc617de70c6f8f3d192513cb161"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "wbr"}
CSS_URL = re.compile(r"url\(\s*(['\"]?)(.*?)\1\s*\)", re.IGNORECASE)


def require(condition, message):
    if not condition:
        raise ValueError(message)


@dataclass
class Element:
    tag: str
    attrs: dict
    ancestors: frozenset
    text: list = field(default_factory=list)

    @property
    def classes(self):
        return set(self.attrs.get("class", "").split())

    @property
    def label(self):
        return " ".join("".join(self.text).split())


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.elements = []
        self.stack = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        ancestors = frozenset(c for item in self.stack for c in item.classes)
        item = Element(tag, dict(attrs), ancestors)
        self.elements.append(item)
        if tag not in VOID:
            self.stack.append(item)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        for item in self.stack:
            item.text.append(data)

    def select(self, tag=None, cls=None):
        return [
            item for item in self.elements
            if (tag is None or item.tag == tag) and (cls is None or cls in item.classes)
        ]


def check_site(site):
    site = site.resolve()
    expected = {f"{route}.html" for route in ("index", *BUILDINGS)}
    expected.update({"assets/style.css", "assets/village.svg", "game/index.html"})
    expected.update(f"assets/{route}.{suffix}" for route in BUILDINGS for suffix in ("css", "svg"))
    paths = list(site.rglob("*"))
    require(not any(p.is_symlink() for p in paths), "output contains a symbolic link")
    files = {p.relative_to(site).as_posix() for p in paths if p.is_file()}
    require(files == expected, f"output file set differs: {sorted(files ^ expected)}")
    for name, digest in HOME_SHA256.items():
        require(hashlib.sha256((site / name).read_bytes()).hexdigest() == digest, f"home baseline changed: {name}")
    game = site / "game/index.html"
    require(hashlib.sha256(game.read_bytes()).hexdigest() == GAME_SHA256, "game bundle changed")
    game_text = game.read_text(encoding="utf-8")
    require("<script language=\"decker\">" in game_text, "game: missing embedded Decker deck")
    require("Gingerwick - The Midnight Bake" in game_text, "game: missing title")
    require(not re.search(r"\b(?:src|href)=[\"']https?://", game_text), "game: external runtime resource")
    pages = {name: Page(site / name) for name in sorted(files) if name.endswith(".html") and name != "game/index.html"}
    svgs = {}
    svg_ids = {}
    for name in sorted(files):
        if name.endswith(".svg"):
            path = site / name
            svg = ET.fromstring(path.read_text(encoding="utf-8"))
            require(svg.tag.rsplit("}", 1)[-1] == "svg", f"{name}: expected an SVG root")
            ids = [node.attrib["id"] for node in svg.iter() if "id" in node.attrib]
            require(len(ids) == len(set(ids)), f"{name}: duplicate SVG IDs")
            svgs[path] = svg
            svg_ids[path] = set(ids)

    def check_ref(value, source):
        require(bool(value), f"{source.name}: empty resource reference")
        url = urlsplit(value)
        require(
            not url.scheme and not url.netloc and not url.query
            and not value.startswith("/") and "\\" not in value,
            f"{source.name}: reference is not a relative local URL: {value}",
        )
        target = (source.parent / unquote(url.path)).resolve() if url.path else source
        require(target.is_relative_to(site) and target.is_file(), f"{source.name}: missing local target: {value}")
        if source.suffix == ".svg":
            require(target == source, f"{source.name}: SVG references must be self-contained: {value}")
        if url.fragment:
            if target.suffix == ".html":
                ids = {e.attrs["id"] for e in pages[target.relative_to(site).as_posix()].elements if "id" in e.attrs}
            elif target in svg_ids:
                ids = svg_ids[target]
            else:
                raise ValueError(f"{source.name}: unsupported fragment target: {value}")
            require(unquote(url.fragment) in ids, f"{source.name}: missing fragment: {value}")

    def check_css(text, source):
        text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
        require(not re.search(r"@import\b", text, re.IGNORECASE), f"{source.name}: CSS imports are not local assets")
        for match in CSS_URL.finditer(text):
            check_ref(match[2].strip(), source)

    for name, page in pages.items():
        require(len(page.select("h1")) == 1, f"{name}: expected one h1")
        require(any(e.label for e in page.select("title")), f"{name}: missing title")
        require(any(e.attrs.get("lang") == "en" for e in page.select("html")), f"{name}: missing lang=en")
        require(
            any(e.attrs.get("name") == "viewport" and "width=device-width" in e.attrs.get("content", "") for e in page.select("meta")),
            f"{name}: missing viewport metadata",
        )
        route = page.path.stem
        expected_css = ["assets/style.css"] + ([] if route == "index" else [f"assets/{route}.css"])
        stylesheets = [e.attrs.get("href") for e in page.select("link") if "stylesheet" in e.attrs.get("rel", "").split()]
        require(stylesheets == expected_css, f"{name}: expected ordered stylesheets {expected_css}")
        require(page.select(cls="static-note"), f"{name}: missing static-baseline notice")
        for item in page.elements:
            require(item.tag not in {"script", "iframe", "object", "embed", "base"}, f"{name}: active or embedded content")
            require(not any(key.startswith("on") or key == "srcdoc" for key in item.attrs), f"{name}: executable attribute")
            for key in ("href", "src"):
                if key in item.attrs:
                    check_ref(item.attrs[key], page.path)
            if item.tag == "img":
                require(bool(item.attrs.get("alt", "").strip()), f"{name}: image lacks alt text")
            if item.tag == "a":
                require(bool(item.label), f"{name}: link lacks visible text")
                require(item.attrs.get("tabindex", "0") == "0", f"{name}: link removed from keyboard order")

    home = pages["index.html"]
    require(any(e.attrs.get("id") == "village" for e in home.select(cls="village-scene")), "home: missing village scene anchor")
    require(any(e.attrs.get("src") == "assets/village.svg" for e in home.select("img")), "home: missing local village illustration")
    game_links = [e for e in home.select("a") if e.attrs.get("href") == "game/index.html"]
    require(len(game_links) == 1 and game_links[0].label, "home: expected one visible game link")
    require(any("Gingerwick" in e.label for e in home.select(cls="intro")), "home: missing game note")
    require(not home.select(cls="incident-heading"), "home: incident details belong on their own pages")
    for route, label in BUILDINGS.items():
        for container in ("building", "text-nav"):
            links = [e for e in home.select("a") if container in e.ancestors and e.attrs.get("href") == f"{route}.html"]
            require(len(links) == 1 and links[0].label == label, f"home: missing named {container} link for {route}")
        page = pages[f"{route}.html"]
        require(
            {"incident-title", f"incident-{route}"} <= page.select("h1")[0].classes,
            f"{route}: missing route-specific h1 marker",
        )
        require(
            [e.attrs.get("src") for e in page.select("img")] == [f"assets/{route}.svg"]
            and "incident-art" in page.select("img")[0].ancestors,
            f"{route}: expected its own illustration in incident-art",
        )
        for cls in ("incident-title", "incident-role", "log-clue", "expected", "observed", "issue", "source-note"):
            require(any(e.label for e in page.select(cls=cls)), f"{route}: missing {cls}")
        require(any("underlying issue" in e.label.lower() for e in page.select("h2")), f"{route}: underlying issue is not labeled")
        require(
            any("return-link" in e.ancestors and e.attrs.get("href") == "index.html#village" for e in page.select("a")),
            f"{route}: missing ordinary return link",
        )

    for name in sorted(files):
        if name.endswith(".css"):
            check_css((site / name).read_text(encoding="utf-8"), site / name)
    for svg_path, svg in svgs.items():
        for node in svg.iter():
            tag = node.tag.rsplit("}", 1)[-1]
            require(tag not in {"script", "foreignObject", "iframe"}, f"{svg_path.name}: active element {tag}")
            for key, value in node.attrib.items():
                key = key.rsplit("}", 1)[-1]
                require(not key.startswith("on") and key != "base", f"{svg_path.name}: executable or base attribute {key}")
                if key == "href":
                    check_ref(value, svg_path)
                if "url(" in value.lower():
                    check_css(value, svg_path)
            if tag == "style" and node.text:
                check_css(node.text, svg_path)
    print(f"verified: {len(pages)} pages, {len(files)} local files, named map/text/return links, no external resources")


def snapshot(site):
    return {
        p.relative_to(site).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(site.rglob("*")) if p.is_file()
    }


def exercise_build(dogbed, site):
    dogbed = Path(shutil.which(dogbed) or dogbed).resolve()
    require(dogbed.is_file() and os.access(dogbed, os.X_OK), f"dogbed is not executable: {dogbed}")
    with tempfile.TemporaryDirectory(prefix="gingerbread-check-") as directory:
        scratch = Path(directory)
        fixture = scratch / "example"
        fixture.mkdir()
        for name in ("src", "data", "assets", "game"):
            shutil.copytree(ROOT / name, fixture / name)
        for name in ("routes.txt", "build.sh", "verify.py"):
            shutil.copy2(ROOT / name, fixture / name)
        env = dict(os.environ, DOGBED=str(dogbed), PYTHONDONTWRITEBYTECODE="1")

        def build(renderer):
            return subprocess.run(
                ["sh", str(fixture / "build.sh")],
                env=dict(env, DOGBED=str(renderer)), text=True, capture_output=True, timeout=60,
            )

        for _ in range(2):
            result = build(dogbed)
            require(result.returncode == 0, f"real build failed:\n{result.stdout}{result.stderr}")
            current = snapshot(fixture / "site")
            if _ == 0:
                require(current == snapshot(site), "generated site is stale; run build.sh first")
                previous = current
            else:
                require(current == previous, "rebuild changed generated paths or SHA-256 contents")
        print(f"passed: deterministic real rebuild, {len(previous)} identical files")

        routes = [line.split("\t")[0] for line in (fixture / "routes.txt").read_text().splitlines() if line and not line.startswith("#")]
        last_template = f"src/{routes[-1]}.knap"
        wrapper = scratch / "fail-renderer"
        wrapper.write_text(
            "#!/usr/bin/env python3\nimport os, sys\n"
            f"if len(sys.argv) > 2 and sys.argv[2] == {last_template!r}:\n"
            " print('injected partial output')\n print('injected last-route failure', file=sys.stderr)\n sys.exit(23)\n"
            f"os.execv({str(dogbed)!r}, [{str(dogbed)!r}, *sys.argv[1:]])\n",
            encoding="utf-8",
        )
        wrapper.chmod(0o755)
        assets = [path for path in sorted((fixture / "assets").iterdir()) if path.suffix in {".css", ".svg"}]
        require(len(assets) == 10, "expected ten source CSS/SVG assets in preservation fixture")
        game_fixture = fixture / "game" / "index.html"
        require(game_fixture.is_file(), "preservation fixture is missing the game bundle")
        for path in assets:
            with path.open("a", encoding="utf-8") as output:
                output.write("\n/* changed asset for preservation check */\n" if path.suffix == ".css" else "\n<!-- changed asset for preservation check -->\n")
        result = build(wrapper)
        require(result.returncode == 23, f"injected renderer failure returned {result.returncode}:\n{result.stdout}{result.stderr}")
        require(snapshot(fixture / "site") == previous, "failed late render changed the previous HTML or assets")
        require(not list(fixture.glob(".site-stage.*")), "failed build left staging or backup directories")
        print("passed: last-route partial-output failure preserves all prior HTML, game, and assets after all 10 source assets change")

        (fixture / "data" / f"{routes[-1]}.json").write_text("{", encoding="utf-8")
        result = build(dogbed)
        require(result.returncode != 0, "real dogbed accepted deliberately invalid JSON")
        require(snapshot(fixture / "site") == previous, "real render failure changed the previous generation")
        require(not list(fixture.glob(".site-stage.*")), "real render failure left staging directories")
        print("passed: real dogbed invalid-JSON failure preserves the previous generation")

        shutil.rmtree(fixture / "site")
        result = build(wrapper)
        require(result.returncode == 23 and not (fixture / "site").exists(), "failed first build published a partial site")
        require(not list(fixture.glob(".site-stage.*")), "failed first build left staging directories")
        print("passed: failed first build publishes nothing and cleans its staging directory")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", nargs="?", type=Path, default=ROOT / "site")
    parser.add_argument("--exercise-build", action="store_true", help="test real rebuilds and failure preservation in a temporary copy")
    parser.add_argument("--dogbed", default=os.environ.get("DOGBED", "dogbed"))
    args = parser.parse_args()
    try:
        check_site(args.site)
        if args.exercise_build:
            exercise_build(args.dogbed, args.site)
    except (OSError, ValueError, ET.ParseError, subprocess.TimeoutExpired) as error:
        print(f"village verification failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
