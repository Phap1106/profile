# PhapLe · Profile

A bilingual portfolio for PhapLe, a full-stack developer and AI integration engineer. It includes project chapters, competition evidence, and an interactive 3D portrait.

Production target: [phap1106.github.io/profile](https://phap1106.github.io/profile/).

## Local development

Requires Node.js 22+, npm, and Python 3.9+.

```bash
npm ci
npm run dev
```

Open [the local portfolio](http://localhost:8766/). The homepage uses the base URL. Sections can be linked directly, for example `#expertise`, `#community`, and `#contact`.

## Check and build

```bash
npx playwright install chromium
npm run check
```

The build packages the static site under `dist/profile/`. Browser tests serve that output from `/profile/`, the same subpath used by GitHub Pages.

## Deployment

The workflow builds and tests pull requests and pushes. After a successful build on `main`, it publishes the static artifact to GitHub Pages. Repository settings must use **Pages → Source → GitHub Actions**.
