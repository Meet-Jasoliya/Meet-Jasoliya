# Meet Jasoliya | pixel profile

Open https://github.com/Meet-Jasoliya/Meet-Jasoliya and create a branch. Upload the contents of this folder at the repository root, replacing the existing lowercase readme.md. Preview the branch and merge when ready. Keep a copy of your previous README if you want to reuse the design.

The included readme.md and assets folder work immediately as a static profile. The activity graphic is a snapshot of the public GitHub calendar. To enable daily refreshes, include build.py, profile.json and the hidden .github/workflows/profile.yml as well. The workflow uses the built-in GitHub token and needs permission to push to the default branch. Run Actions → Refresh pixel profile → Run workflow to refresh on demand.

Edit profile.json to adjust the four featured projects, links, skills, bio and banner. Keep about lines under 66 characters and tools under 16 characters. The portrait crop in build.py is tuned to the current GitHub photo. Add personal Markdown outside the pixel:start and pixel:end comments to preserve it across builds. The HEAD labels are a visual bio, not real commits.

Active days count dates with at least one contribution in the returned calendar. The language chart counts primary languages among up to 100 recently pushed original public repos with language data. The four most common are shown.

Local refresh requires Python 3.12, Pillow, DejaVu Sans Mono and authenticated GitHub CLI. Run python build.py from the repository. The --preview option is a separate offline robot demo that overwrites the generated block, so use it only in a temporary copy.
