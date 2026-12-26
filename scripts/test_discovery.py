"""Offline regression tests. Run python3 -B scripts/test_discovery.py."""
import base64
import json
import unittest
from unittest.mock import patch

import build
import discovery as d


def feed(title="Orchid World Model", ident="2401.12345"):
    return f"""<feed xmlns="http://www.w3.org/2005/Atom"><entry>
    <id>http://arxiv.org/abs/{ident}v3</id><title>{title}</title>
    <updated>2024-05-01T12:00:00Z</updated><published>2023-12-31T21:30:00Z</published>
    </entry></feed>""".encode()


def source(name="Orchid", **kwargs):
    return dict(name=name, owner=dict(login=build.ORG), private=False, visibility="public",
                default_branch="main", forks_count=0, stargazers_count=1, **kwargs)


class TestDiscovery(unittest.TestCase):
    text = "# Orchid World Model\n[Paper](https://arxiv.org/pdf/2401.12345v2.pdf)"
    releases = ()

    def github(self, path):
        if "/readme?" in path:
            return dict(encoding="base64", content=base64.b64encode(self.text.encode()).decode())
        if "/releases?" in path:
            return self.releases
        if "/commits/" in path:
            return {"sha": "a" * 40}
        if path.startswith("orgs/"):
            return [source(n) for n in build.curated() + ["Orchid", "Orchid-Code", build.ORG, ".github"]]
        self.fail(path)

    @patch("discovery.public", return_value=feed())
    def test_new_repos_and_duplicate_paper(self, _):
        with patch.object(build, "fetch", self.github):
            snapshot = build.refresh({})
        files, pins = build.generate(json.loads(json.dumps(snapshot)))
        text = files["README.md"]
        timeline, index = text.split("## Lifelong Agents")
        self.assertEqual(timeline.count("2023-12-31"), 1)
        self.assertNotIn("2024-05-01", timeline)
        self.assertIn("Other/Orchid/", index.split("## World Models & Memory")[1])
        self.assertIn("Other/Orchid-Code/code", pins)
        profile = files["profile/README.md"]
        self.assertIn(build.HUB + "/tree/main/Other/Orchid/", profile)
        self.assertNotIn("](./", profile)
        self.assertIn("Can an agent predict the consequences of its actions?", timeline)
        self.assertIn("Can an agent predict the consequences of its actions?", profile)
        self.assertNotIn("### Get the code", profile)
        self.assertNotIn("Other/.github/code", pins)
        self.assertNotIn("Other/" + build.ORG + "/code", pins)
        self.assertEqual(build.generate(snapshot), (files, pins))

    @patch("discovery.public", return_value=feed())
    def test_slogan_on_both_pages(self, _):
        self.text += "\n<!-- Slogan: How do actions change a scene? -->"
        with patch.object(build, "fetch", self.github):
            files, _ = build.generate(build.refresh({}))
        for key in ("profile/README.md", "README.md"):
            self.assertIn('[How do actions change a scene?](https://arxiv.org/abs/2401.12345 "arXiv preprint")', files[key])

    def test_motivation_without_an_explicit_slogan(self):
        repo = source(description="Official implementation of Orchid")
        self.assertIn("past experience", d.motivation(repo, "", "Orchid Memory", d.WORLD))
        self.assertEqual(d.motivation(repo, "How do we remember objects?", "", d.WORLD),
                         "How do we remember objects?")
        self.assertEqual(d.motivation(repo, "Slogan: One robot. Many tasks.", "", d.AGENTS),
                         "One robot. Many tasks.")

    def test_topics_and_signals(self):
        self.assertEqual(d.classify(source(topics=["lifelong-agents"]), "Memory", ""), d.AGENTS)
        self.assertEqual(d.classify(source(), "A JEPA world model for agents", ""), d.WORLD)
        self.assertEqual(d.classify(source(), "Brain-computer interface with EEG reward models", ""), d.HUMAN)
        self.assertEqual(d.classify(source(), "Long-horizon planning benchmark", ""), d.AGENTS)
        self.assertEqual(d.classify(source(), "跨事件记忆", ""), d.WORLD)
        self.assertEqual(d.classify(source(), "Tools", ""), d.PENDING)

    def test_no_paper_and_no_invented_date(self):
        self.text = "# Demo\n## References\n[Paper](https://arxiv.org/abs/2401.12345)"
        with patch("discovery.public") as request:
            info = d.discover(source(created_at="2025-01-01"), "a"*40, {}, self.github)
            request.assert_not_called()
        self.assertFalse(info["papers"])
        self.assertNotIn("release", info)

    def test_first_stable_release(self):
        self.text = "# Demo"
        self.releases = [dict(tag_name="v2", published_at="2024-06-12"),
                         dict(tag_name="v1", published_at="2024-02-11"),
                         dict(tag_name="rc", published_at="2024-01-01", prerelease=True)]
        info = d.discover(source(), "a"*40, {}, self.github)
        self.assertEqual(info["release"]["date"], "2024-02-11")
        self.assertTrue(info["release"]["url"].endswith("/tag/v1"))

    @patch("discovery.public", return_value=feed())
    def test_title_match_and_retry(self, request):
        self.text = "# Orchid World Model for Long Horizon Actions"
        self.assertEqual(d.identify(source(), self.text, d.heading(self.text)), [])
        request.return_value = feed(self.text[2:])
        old = d.discover(source(), "a"*40, {}, self.github)
        self.assertEqual(len(old["papers"]), 1)
        request.side_effect = TimeoutError()
        self.assertEqual(d.discover(source(), "b"*40, old, self.github)["papers"], old["papers"])

    def test_ambiguous_citations(self):
        with patch("discovery.public", return_value=feed("Unrelated paper")):
            self.assertFalse(d.identify(source(), self.text + "\n[Paper](https://arxiv.org/abs/2402.22222)", "Orchid"))
            self.assertFalse(d.identify(source(fork=True), self.text, "Orchid"))

    def test_doi_and_acl(self):
        msg = dict(DOI="10.1234/test", title=["Demo"], type="journal-article")
        msg["published-online"] = {"date-parts": [[2024, 7]]}
        with patch("discovery.public", return_value=json.dumps({"message": msg})):
            self.assertEqual(d.resolve("doi", msg["DOI"])["date"], "2024-07")
        bib = b'@inproceedings{demo,\n title = "Demo",\n month = oct,\n year = "2024",\n url = "https://aclanthology.org/2024.test.1/",\n}'
        with patch("discovery.public", return_value=bib):
            self.assertEqual(d.resolve("acl", "2024.test.1")["date"], "2024-10")
        self.assertEqual(d.candidates("https://aclanthology.org/2024.test.1.pdf"), {("acl", "2024.test.1")})

    def test_curated_duplicate(self):
        works = build.WORKS.copy()
        works["Other/Copy"] = dict(events=[dict(date="2023-01-01", label="arXiv preprint",
                                                url=works["MOST"]["links"]["Paper"])])
        self.assertEqual(build.timeline(works), build.timeline(build.WORKS))


if __name__ == "__main__":
    unittest.main()
