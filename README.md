# Aleksei Shakirov’s scientific portfolio

The site uses static HTML, CSS and JavaScript. The home page covers research projects, selected publications, appointments, education and research software. The publications page includes the full bibliography. Search and the year filter run in the browser, and the citations remain readable with JavaScript disabled.

## Preview locally

From the CV workspace, run the server and open [the local preview](http://localhost:4173/).

```sh
cd scientific-site
python3 -m http.server 4173 --directory public
```

## Deploy to Vercel

For a direct upload, drop the `public/` folder into [Vercel Drop](https://vercel.com/drop). [Vercel Drop guide](https://vercel.com/kb/guide/vercel-drop-vs-netlify-drop)

Import a Git repository in Vercel. Set **Root Directory** to `scientific-site` if this folder is inside the repository, or use the repository root if you uploaded the folder's contents as a standalone project. The included `vercel.json` uses the **Other** framework preset and serves `public/` directly. Deployment requires no build, dependency installation or environment variables. [Vercel build settings](https://vercel.com/docs/builds/configure-a-build)

You can also deploy from this directory using the [Vercel CLI](https://vercel.com/docs/cli/deploy).

```sh
npx vercel
npx vercel --prod
```

## Update content

Edit `public/index.html` for the academic profile and selected publications. The profile is based on `CV/cv-postdoc-cover.html`, and the selected papers and contributions come from `CV/cv-postdoc.tex`.

To refresh the full bibliography from `CV/own-bib.bib`, run this from the CV workspace. The script uses Biber to parse the BibLaTeX file and Python to regenerate the citations in `public/publications/index.html`.

```sh
python3 scientific-site/refresh_publications.py
```

If using the workspace's cached Tectonic Biber, pass `--biber ~/.cache/cv-tectonic/bin/tectonic-biber`. A standalone copy of the site can refresh its citations by passing `--bib /path/to/own-bib.bib`. After rebuilding the academic PDFs, copy them into `public/downloads/` using the site filenames.

## Figure credit

The RED-100 detector cutaway crops panel 1a from D. Yu. Akimov et al., “RED-100 detector for the first observation of the elastic coherent neutrino scattering off xenon nuclei,” *Journal of Physics: Conference Series* 675, 012016 (2016). [Published paper](https://doi.org/10.1088/1742-6596/675/1/012016) · [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)

Cochineal and Cabin are served locally. Their licenses are included in `public/assets/fonts/`.
