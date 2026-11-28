# Sepia

Sepia is a standalone tabletop character app.

**Live app:** https://chase0351.github.io/Sepia/

## Branches

| Branch | Purpose |
| --- | --- |
| [development](https://github.com/chase0351/Sepia/tree/development) | Ongoing changes and testing. Changes here do not automatically update the live app. |
| [main](https://github.com/chase0351/Sepia/tree/main) | The approved version published on GitHub Pages. |

## Local development

From the checkout on `development`, start the local preview with Python 3.

```sh
python -B -m http.server 4173 --bind 127.0.0.1
```

Open [the local preview](http://127.0.0.1:4173/) and refresh after editing `index.html`. Use `git pull --ff-only` to bring in changes from GitHub and `git push` to publish your development commits.

## Release process

1. Make and review app changes on `development`.
2. Wait for the owner to explicitly request publication.
3. Merge the approved changes into `main`.
4. Check that the **Publish Sepia** workflow succeeds.

Changes to `index.html` or `.nojekyll` on `main` trigger publication. The publishing workflow also supports a manual redeployment of `main`; its jobs skip runs from other branches. Documentation-only changes do not deploy.

See [AGENTS.md](AGENTS.md) for the development and release instructions followed by coding assistants.
