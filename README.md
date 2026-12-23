# AfroDawn Games website

The site at https://afrodawn.github.io/ . GitHub Actions builds it and publishes it to GitHub Pages (Settings > Pages > Source: GitHub Actions).

## How LOCOCHO gets onto the site
The workflow in `.github/workflows/deploy.yml` does it:
- **With the `LOCOCHO_READ_TOKEN` secret** (a read-only token for AfroDawn/LOCOCHO), it exports the game from LOCOCHO's `main` branch with Godot and copies in LOCOCHO's devlog notes. Every 6 hours it checks LOCOCHO, and it rebuilds when `config/version` in project.godot changes or new devlog notes land. You can also run it any time from the Actions tab.
- **Without the secret**, it uses the newest `lococho-web-*.zip` attached to this repo's releases.

GitHub turns off scheduled workflows after 60 days with no commits to this repo. If the checks stop, run the workflow once by hand from the Actions tab to switch them back on.

## Folders
- `src/template.html`: the page itself: layout, text and styles.
- `devlog/<version>.md`: one file per update, with images in `img/devlog/<version>/`. When the token is set, these come from LOCOCHO's `devlog/<version>/changelog.md` automatically.
- `tools/build.py`: builds `index.html` from the template and the devlog posts.
- `tools/import_devlog.py`: copies LOCOCHO's devlog folder into the site.

## Change the site
Edit `src/template.html`, run `python3 tools/build.py` to check it, then commit and push. Every push to `main` republishes.

## Custom domain
In Settings > Pages, enter the domain and follow GitHub's DNS steps.
