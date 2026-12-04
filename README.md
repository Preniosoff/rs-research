# R&S — Research & Supervision

Static landing page for **R&S (Research & Supervision)**, an independent scientific research initiative exploring continuous AI-assisted exploration under human supervision.

## Repository Structure

```text
.
├── index.html          # Single-page English document and semantic structure
├── styles.css          # Monochrome editorial layout and responsive design
├── script.js           # Procedural phase-space visualization and UI interactions
├── favicon.svg         # Typographic R&S vector icon
├── assets/
│   ├── og-image.png    # Open Graph preview image (1200x630)
│   └── og-image.svg    # Vector source for the Open Graph image
├── .nojekyll            # Disables Jekyll processing on GitHub Pages
└── README.md
```

## Optional Configuration

No placeholder email addresses or external URLs are included by default. Once an institutional email address or public repository URL is available, set them at the top of `script.js`:

```js
const SITE_CONFIG = {
  contactEmail: 'contact@example.org',
  githubUrl: 'https://github.com/your-org/your-repo'
};
```

When non-empty, the contact link appears in the **About** section and the repository link appears in the footer.

## Local Preview

Serve the directory with any static HTTP server:

```bash
python3 -m http.server 8080
```

Then open `http://localhost:8080`.

## Deploying to GitHub Pages

All asset references use relative paths (`./styles.css`, `./script.js`, `./favicon.svg`, `./assets/og-image.png`), so the site works both at a custom root domain and in a GitHub Pages repository subdirectory (`https://<username>.github.io/<repository>/`).

1. Create a new repository on GitHub and push the contents of this directory to the `main` branch:

   ```bash
   git init
   git add .
   git commit -m "Initial R&S site"
   git branch -M main
   git remote add origin https://github.com/<username>/<repository>.git
   git push -u origin main
   ```

2. Open the repository on GitHub and go to **Settings → Pages**.
3. Under **Build and deployment**, set **Source** to **Deploy from a branch**.
4. Select branch **`main`** and folder **`/ (root)`**, then click **Save**.
5. After the deployment workflow finishes (typically under one minute), the site will be live at `https://<username>.github.io/<repository>/`.

### Custom Domain (Optional)

If you attach a custom domain under **Settings → Pages → Custom domain**, GitHub automatically creates a `CNAME` record file in the repository root. Update the Open Graph `og:image` and `twitter:image` URLs to absolute HTTPS URLs if required by external link preview crawlers.
