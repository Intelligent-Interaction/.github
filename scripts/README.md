# Maintaining the research index

[Back to the research index](../README.md)

The public organization profile and the repository index share a catalog. Each project has a short guide and one or more Git submodules. A submodule records the original repository and commit. Open issues and submit code changes in that repository. Its license and data terms continue to apply.

## Edit a project

Edit [catalog.py](catalog.py) to change research questions, links, grouping or instructions. Each repository belongs to one project. The generated pages are replaced during refresh.

From a clean checkout of the hub, use Python 3.10 or later and Git.

```bash
python3 -B scripts/build.py --refresh --stage
python3 -B scripts/build.py --check
git diff --cached --stat
git diff --cached --submodule=short
```

Review and commit the changes together with the catalog edit. For an offline rebuild, omit `--refresh`. Use `git submodule update --init --recursive` in a clean Git clone to populate the pinned code. A downloaded source archive has no Git metadata.

## Automation

The workflow checks public organization repositories daily at 01:23 UTC, on relevant pushes to main and on manual dispatch. It reads the GitHub API, refreshes per-repository counts and pins the latest default-branch commits. It never runs project code. It commits only changes to the hub. The workflow needs Actions enabled and permission to write contents on main. If branch rules prevent direct updates, use the local commands above and submit the changes by pull request.

New public repositories with content are listed under **More projects** with an initial description from GitHub About or their primary language. Add a catalog entry to curate the description or group companion repositories. Dot-prefixed repositories and private projects are ignored. When moving a project from Other to a curated folder, remove its old generated README and gitlink from the index in the same change.

If a listed repository disappears, the job stops before writing. Review the change, remove or rename its entry in the catalog and snapshot, and remove obsolete Git links and pages. Retry after transient API failures. Statistics count stars and forks across the listed repositories, including multiple stars from a person who starred different projects.
