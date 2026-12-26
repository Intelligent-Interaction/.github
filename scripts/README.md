# Maintaining the research index

[Back to the research index](../README.md)

The public organization profile and the repository index share a catalog. Each project has a short guide and one or more Git submodules. A submodule records the original repository and commit. Open issues and submit code changes in that repository. Its license and data terms continue to apply.

## Edit a project

Edit [catalog.py](catalog.py) to change project descriptions, links, grouping or instructions. The research questions and curated milestones live in [build.py](build.py). Each repository belongs to one project. The generated pages are replaced during refresh.

From a clean checkout of the hub, use Python 3.10 or later and Git.

```bash
python3 -B scripts/test_discovery.py
python3 -B scripts/build.py --refresh --stage
python3 -B scripts/build.py --check
git diff --cached --stat
git diff --cached --submodule=short
```

Review and commit the changes together with the catalog edit. For an offline rebuild, omit `--refresh`. Use `git submodule update --init --recursive` in a clean Git clone to populate the pinned code. A downloaded source archive has no Git metadata.

## Automation

The workflow checks public organization repositories daily at 01:23 UTC, on relevant pushes to main and on manual dispatch. It reads the GitHub API, refreshes per-repository counts and pins the latest default-branch commits. It never runs project code. It commits only changes to the hub. The workflow needs Actions enabled and permission to write contents on main. If branch rules prevent direct updates, use the local commands above and submit the changes by pull request.

The [flagship publisher](https://github.com/Intelligent-Interaction/Intelligent-Interaction/actions/workflows/publish.yml) imports the generated pages and submodule revisions daily at 02:41 UTC. For an immediate update, run [Update research index](https://github.com/Intelligent-Interaction/.github/actions/workflows/catalog.yml) first and wait for success before running the publisher.

## Adding a research repository

New public repositories with commits are discovered automatically. The index skips hidden names, the flagship and private projects. Existing curated projects keep their editorial entries. For a new project, use a descriptive GitHub About field and put the paper title and link near the top of the README. A Markdown link labeled **Paper** pointing to the arXiv abstract, DOI or ACL Anthology entry works well.

[Discovery](discovery.py) uses project topics, paper or README title, repository name, description and introductory text. To choose an area explicitly, set one GitHub topic.

| Topic | Research area |
| --- | --- |
| `lifelong-agents` | Lifelong Agents |
| `world-models-memory` | World Models & Memory |
| `human-ai-symbiosis` | Human–AI Symbiosis |

Unclear projects stay in **More projects** until a stronger signal is available. Automatically indexed directories live in `Other/<repository>/` even when the project appears under a named area.

## Writing a milestone

The organization profile and flagship show the same dated milestones. Project names open the flagship folders. Each short line links to the source and carries the event type as its link title. Curated wording lives in `RELEASES` in [build.py](build.py). For new repositories, a single line near the top of the README can supply the wording directly.

```markdown
<!-- Slogan: What changes when a robot tries a different action? -->
```

A line beginning with **Motivation:** or **Slogan:** works too. Otherwise the index looks for a short question in the introduction or a concise action statement in GitHub About. If neither is present, it selects a research question by topic. Unclassified work without a matching question falls back to a title or summary.

## Timeline sources

- arXiv uses the first submission date. A sufficiently long README heading can also match an exact arXiv title when there is no identifier.
- DOI metadata comes from Crossref. ACL Anthology entries use their bibliographic record with Crossref as a fallback. Dates retain the precision of the source.
- Without a verified paper, the first stable GitHub release can appear as a separately labeled event. Repository creation and commit timestamps never stand in for publication dates.
- Ambiguous references are skipped. Check the Actions log for unresolved projects. Subsequent refreshes retry, so adding the paper later works. The snapshot preserves verified milestones through lookup failures. Curated events take priority over duplicate URLs.

To correct an association, edit the source README and review its cached entry in [snapshot.json](snapshot.json). To group companion repositories or supply other publication sources, add an entry in the catalog and a dated milestone to `RELEASES` in the generator. When moving a project from Other to a curated folder, remove its old generated README and gitlink from the index in the same change.

If a listed repository disappears, the job stops before writing. Review the change, remove or rename its entry in the catalog and snapshot, and remove obsolete Git links and pages. Retry after transient API failures. Statistics count stars and forks across the listed repositories, including multiple stars from a person who starred different projects.
