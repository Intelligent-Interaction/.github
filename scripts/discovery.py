"""Resolve publication metadata for public, uncurated repositories. Standard library only."""
import base64
import json
import re
import time
import unicodedata
from datetime import date
from html import unescape
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

AGENTS = "Lifelong Agents"
WORLD = "World Models & Memory"
HUMAN = "Human–AI Symbiosis"
PENDING = "More projects"
TOPICS = {"lifelong-agents": AGENTS, "world-models-memory": WORLD,
          "world-models-and-memory": WORLD, "human-ai-symbiosis": HUMAN}

# Prefer specific signals over generic mentions of agents in model papers.
TERMS = [
    (HUMAN, r"\b(eeg|ecog|emg|bci|electroencephalography|brain computer|brain machine|human ai symbiosis|neural interfaces?)\b|脑电|脑机|人机共生"),
    (WORLD, r"\b(world models?|memory|memories|jepa|vla|vision language action|latent dynamics|video generation|action models?)\b|世界模型|记忆|视频生成"),
    (AGENTS, r"\b(agents?|agentic|graphs?|benchmarks?|planning|planner|reasoning|task planning|bench|evaluation|robotics? runtime)\b|智能体|图谱|基准|评测|规划"),
    (WORLD, r"\b(models?|modeling|modelling|transformers?)\b|模型"),
]


def classify(repo, title, intro):
    topics = repo.get("topics") or []
    explicit = {TOPICS[t] for t in topics if t in TOPICS}
    if explicit:
        return explicit.pop() if len(explicit) == 1 else PENDING
    for source in (" ".join(topics), title, repo["name"] + " " + (repo.get("description") or ""), intro):
        words = re.sub(r"([a-z])([A-Z])", r"\1 \2", source)
        words = re.sub(r"[\W_]+", " ", words).lower()
        for area, pattern in TERMS:
            if re.search(pattern, words):
                return area
    return PENDING


def clean(text):
    plain = unescape(re.sub(r"<[^>]*>", " ", text))
    return " ".join(re.sub(r"[^\w .,()–—+/?！!？-]", " ", plain).split())[:180]


def norm(text):
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", text).casefold())


def heading(text):
    match = re.search(r"(?im)^#\s+([^\n]+)|(?is:<h1\b[^>]*>(.*?)</h1>)", text)
    if not match:
        return ""
    return clean(re.sub(r"\]\([^)]+\)", "", match[1] or match[2]))


ARXIV = re.compile(r"(?i)(?:\barxiv\.org/(?:abs|pdf|html)/|\barxiv\s*:\s*|\beprint\s*=\s*[{\"']?|10\.48550/arxiv\.)(\d{4}\.\d{4,5})(?:v\d+)?(?!\d)")
DOI = re.compile(r"(?i)\b10\.\d{4,9}/[-._a-z0-9/+]+")
ACL = re.compile(r"(?i)\baclanthology\.org/((?:\d{4}\.[a-z0-9.-]+\.\d+|[A-Z]\d\d-\d{4}))(?:\.pdf)?/?(?=[\s?#<>)\"']|$)")
STOP = re.compile(r"(?im)^\s*#{1,6}\s*(?:related work|references|bibliography|acknowledg\w*|baselines?|prior work|credits|参考文献|相关工作)\b")


def candidates(text):
    """Ignore references. Prefer a single identifier per source in the project header."""
    section = STOP.split(text, 1)[0]
    for part in (section[:4500], section[:40000]):
        found = {("arxiv", x) for x in ARXIV.findall(part)}
        for raw in DOI.findall(part):
            key = raw.rstrip("./").lower()
            if key.startswith("10.48550/arxiv."):
                continue
            if key.startswith("10.18653/v1/"):
                found.add(("acl", key.split("/")[-1]))
            elif len(key) < 180:
                found.add(("doi", key))
        found.update(("acl", x) for x in ACL.findall(part))
        if found:
            return found
    return set()


def valid_date(value):
    if not re.fullmatch(r"\d{4}(?:-\d{2}(?:-\d{2})?)?", value):
        raise ValueError("Invalid publication date")
    if date.fromisoformat((value + "-01-01")[:10]) > date.today():
        raise ValueError("Future publication date")
    return value


def record(title, when, label, url):
    if not clean(title):
        raise ValueError("Empty title")
    return dict(title=clean(title), date=valid_date(when), label=label, url=url)


_last_arxiv = 0.0


def public(url):
    # Separate from the authenticated GitHub client. Only fixed providers are queried.
    global _last_arxiv
    if url.startswith("https://export.arxiv.org/"):
        time.sleep(max(0, 3.1 - (time.monotonic() - _last_arxiv)))
        _last_arxiv = time.monotonic()
    request = Request(url, headers={"User-Agent": "Intelligent-Interaction-index/1.0 (+https://github.com/Intelligent-Interaction)"})
    with urlopen(request, timeout=12) as response:
        return response.read(2_000_000)


def arxiv(query, key=None, title=None):
    feed = ET.fromstring(public("https://export.arxiv.org/api/query?" + query))
    results = []
    for entry in feed.findall("{*}entry"):
        ident = ARXIV.search(entry.findtext("{*}id", ""))
        name = entry.findtext("{*}title", "")
        if not ident or (key and ident[1] != key) or (title and norm(title) != norm(name)):
            continue
        results.append(record(name, entry.findtext("{*}published", "")[:10],
                              "arXiv preprint", "https://arxiv.org/abs/" + ident[1]))
    if len(results) == 1:
        return results[0]
    if key:
        raise ValueError("Unverified arXiv identifier")
    return None


def crossref(key):
    item = json.loads(public("https://api.crossref.org/works/" + quote(key, safe="/")))["message"]
    if item["DOI"].lower() != key.lower() or item["type"] not in {
        "journal-article", "proceedings-article", "book-chapter", "posted-content"
    }:
        raise ValueError("Unverified publication")
    for field in ("published-online", "published", "published-print", "issued"):
        if field in item:
            parts = item[field]["date-parts"][0]
            label = "Preprint" if item["type"] == "posted-content" else "Publication"
            return record(item["title"][0], "-".join(f"{v:02d}" for v in parts), label, "https://doi.org/" + key)
    raise ValueError("Missing publication date")


ERRORS = (URLError, OSError, ValueError, TypeError, KeyError, IndexError, AttributeError, ET.ParseError)


def resolve(kind, key):
    if kind == "arxiv":
        try:
            return arxiv("id_list=" + key, key=key)
        except (URLError, OSError, ET.ParseError):
            url = "https://arxiv.org/abs/" + key + "v1"
            html = public(url).decode()
            meta = dict(re.findall(r'name="citation_(title|date|arxiv_id)" content="([^"]+)"', html))
            if meta["arxiv_id"] not in (key, key + "v1"):
                raise ValueError("Wrong arXiv paper")
            return record(meta["title"], meta["date"].replace("/", "-"),
                          "arXiv preprint", url[:-2])
    if kind == "doi":
        return crossref(key)
    url = "https://aclanthology.org/" + key + "/"
    try:
        bib = public(url.rstrip("/") + ".bib").decode()
        def field(name):
            m = re.search(r'(?im)^\s*' + name + r'\s*=\s*(.+?)\s*,?\s*$', bib)
            return m[1].strip(' "{}') if m else ""
        if key.lower() not in field("url").lower():
            raise ValueError("Wrong ACL paper")
        month = field("month").lower()
        months = "jan feb mar apr may jun jul aug sep oct nov dec".split()
        suffix = f"-{months.index(month[:3])+1:02d}" if month[:3] in months else ""
        return record(field("title"), field("year") + suffix, "ACL Anthology", url)
    except ERRORS:
        paper = crossref("10.18653/v1/" + key)
        return dict(paper, url=url, label="ACL Anthology")


def identify(repo, text, title):
    about = repo.get("description") or ""
    front = (repo.get("homepage") or "") + "\n" + about + "\n" + text
    ids = candidates(front)
    if repo.get("fork"):
        return []
    if not ids:
        # Never search for a short acronym or choose a fuzzy title match.
        if len(title.split()) >= 6 and len(title) >= 36 and title.isascii():
            match = arxiv("search_query=ti:" + quote('"' + title + '"') + "&max_results=3", title=title)
            if match:
                return [match]
        return []
    if len(ids) > 4:
        return []
    matched = []
    for kind, key in sorted(ids):
        lines = [line for line in front[:4500].splitlines() if key.lower() in line.lower()]
        direct = any(re.search(r"(?i)\b(?:our paper|paper|preprint|publication)\b|论文|本文", line)
                     and not re.search(r"(?i)\b(?:baseline|related|based on|inspired by|previous|other)\b", line)
                     for line in lines)
        direct |= bool(lines and (key.lower() in (repo.get("homepage") or "").lower()
                                 or any(re.search(r"(?i)\[(?:arxiv|doi)\]|^arxiv\s*:", line) for line in lines)))
        try:
            paper = resolve(kind, key)
        except ERRORS as exc:
            print(f"{repo['name']}: {kind} lookup deferred ({type(exc).__name__})")
            continue
        paper_title = norm(paper["title"])
        aliases = [repo["name"], re.split(r"[:：]", title)[0]]
        same = any(len(norm(a)) >= 4 and paper_title.startswith(norm(a)) for a in aliases)
        same |= len(paper_title) >= 20 and paper_title in norm(front[:4500])
        if same or (direct and len(ids) == 1):
            matched.append(paper)
    # Allow a preprint and its proceedings version without indexing unrelated citations.
    if len({norm(p["title"]) for p in matched}) > 1:
        return []
    return list({p["url"]: p for p in matched}.values())


def first_release(fetch, base):
    stable = []
    for page in range(1, 6):
        rows = fetch(f"{base}/releases?per_page=100&page={page}")
        stable.extend(r for r in rows if not r.get("draft") and not r.get("prerelease") and r.get("published_at"))
        if len(rows) < 100:
            break
    else:
        return None
    if stable:
        release = min(stable, key=lambda r: r["published_at"])
        url = "https://github.com/" + base.removeprefix("repos/") + "/releases/tag/" + quote(release["tag_name"], safe="/")
        return dict(date=valid_date(release["published_at"][:10]), label="GitHub release", url=url)


def motivation(repo, text, title, area):
    """Use author copy first. Otherwise pose a question without claiming results."""
    front = STOP.split(text[:4500], 1)[0]
    line = re.search(r"(?im)^[ \t]*(?:<!--[ \t]*)?(?:motivation|slogan|tagline)[ \t]*[:：][ \t]*([^\n]+?)(?:[ \t]*-->)?[ \t]*$", front)
    if line and clean(line[1]):
        return clean(line[1])
    description = clean(repo.get("description") or "")
    for sentence in [description] + front.splitlines():
        phrase = clean(sentence)
        if 15 <= len(phrase) <= 98 and phrase.endswith(("?", "？")):
            return phrase
    if re.match(r"(?i)^(learn|build|teach|make|turn|give|let|remember|test|explore|predict|plan|understand|discover)\b", description):
        return description
    topic = re.sub(r"[\W_]+", " ", (title + " " + description).lower())
    prompts = [
        (r"\beeg\b|脑电", "What can brain signals tell a robot about human intent?"),
        (r"\bcausal\b|因果", "How can past interactions reveal what causes an outcome?"),
        (r"\bmemory\b|\bmemories\b|记忆", "Which parts of past experience will matter for the next decision?"),
        (r"\bworld models?\b|\bjepa\b|世界模型", "Can an agent predict the consequences of its actions?"),
        (r"\bbenchmarks?\b|\bbench\b|基准|评测", "Which tasks reveal the limits of today’s agents?"),
        (r"\bgraphs?\b|图谱", "How can connections between facts guide the next action?"),
        (r"\bplanning\b|规划", "How should a plan change when the world changes?"),
    ]
    for pattern, question in prompts:
        if re.search(pattern, topic):
            return question
    return {
        AGENTS: "How can agents learn from experience across tasks?",
        WORLD: "What must a model remember to anticipate what comes next?",
        HUMAN: "How can people and AI learn from each other?",
    }.get(area, title or description or f"Explore {repo['name']}.")


def discover(repo, sha, old, fetch):
    name = repo["name"]
    base = "repos/" + repo["owner"]["login"] + "/" + name
    saved = {k: old[k] for k in ("area", "summary", "papers", "release", "tagline") if k in old}
    about = clean(repo.get("description") or "")
    fallback = about or f"Project files and documentation for {name}."
    try:
        try:
            readme = fetch(f"{base}/readme?ref={sha}")
            if readme.get("encoding") != "base64":
                raise ValueError("Unsupported README encoding")
            text = base64.b64decode(readme["content"]).decode("utf-8", "replace")[:60000]
        except HTTPError as error:
            if error.code != 404:
                raise
            text = ""
        title = heading(text)
        try:
            papers = identify(repo, text, title)
        except ERRORS:
            papers = []
            print(f"{name}: paper search deferred")
        if not papers and candidates((repo.get("homepage") or "") + "\n" + (repo.get("description") or "") + "\n" + text):
            print(f"{name}: ambiguous paper, review the project links")
        prior = saved.get("papers", [])
        if not papers:
            papers = prior
        elif prior and norm(prior[0]["title"]) == norm(papers[0]["title"]):
            papers = list({p["url"]: p for p in prior + papers}.values())
        paper_title = papers[0]["title"] if papers else ""
        area = classify(repo, paper_title or title, clean(STOP.split(text, 1)[0][:2000]))
        result = dict(area=area, summary=about or paper_title or fallback, papers=papers)
        result["tagline"] = motivation(repo, text, paper_title or title, area)
        if area == PENDING:
            print(f"{name}: no confident research area, check GitHub topics")
    except ERRORS as exc:
        print(f"{name}: metadata unavailable ({type(exc).__name__}), retry next refresh")
        result = dict(summary=fallback, area=classify(repo, "", ""))
        result["tagline"] = motivation(repo, "", "", result["area"])
        result.update(saved)
    if saved.get("release"):
        result["release"] = saved["release"]
    elif not result.get("papers"):
        try:
            release = first_release(fetch, base)
            if release:
                result["release"] = release
        except ERRORS as exc:
            print(f"{name}: release lookup deferred ({type(exc).__name__})")
    if not result.get("release") and not result.get("papers"):
        print(f"{name}: no verified date yet, skipping timeline")
    return result
