# wm-content

The WebMagic Informatica course content library (private). Lessons and labs are written once and named by a
**key**; a course is an ordered list of those keys. One lesson can serve many courses, with one video and one fix.

The website (`wm-lms`) holds code only; the public renderer (`wm-course-renderer`) turns video scripts into videos.
Plan: wm-lms `docs/BLUEPRINT.md`, Phase 10 (10b to 10e). Work items: wm-lms `docs/TRACKER.md` (P10-10 onwards).

## Layout

```
lessons/<key>/            one lesson, e.g. lessons/core-git.01/
  lesson.md               the reading text shown on the lesson page
  video.json              the renderer script (no LMS lesson id: that is deployment data)
  video.hi.json           the Hindi (Hinglish) script, where there is one
  quiz.json               a lesson-level quiz, only if a lesson has one (none yet)
  meta.json               title, minutes, brief, used_by, who wrote it
labs/<key>/               one lab, e.g. labs/git-for-beginners.01-1/
  guide.md                the step-by-step guide (guide.html for the Azure Foundation labs, kept as HTML)
  meta.json               title, minutes and the lab plan (env, steps, done_when, cleanup)
  video.json              the lab walkthrough script, where there is one (`"kind": "lab"`, wm-lms LV-04)
  video.hi.json           its Hindi script, where there is one
courses/<slug>.yaml       a course: page copy, tools, and ordered sections of lesson keys, lab keys and the quiz
courses/<slug>/quizzes/   the course's section quizzes (NN.json)
courses/<slug>/reports/   generator reports: REPORT.md, usage.json (tokens and cost), failures.json, batch.json
courses/azure-foundation/icons/   Azure service icons for the course's tools
state/lms-ids.json        deployment data: the LMS lesson id of each key, per course (not content)
generator/inputs/         the generator's working files: library.json, catalog-plan.json, published lessons,
                          approved samples and old course dumps (courses/*.json)
tools/curriculum/         the course generator (Claude API), build-bundle and build-azure
tools/validate.py         checks the whole library and prints a summary (CI runs it)
tools/lms_import.py       loads courses into the site (below)
tools/renderer_sync.py    writes the renderer's job files from the video scripts (below)
tools/check_bundles.py    proved the move from wm-lms (P10-10); outline courses differ since the P10-05 Markdown fix
tools/migrate_from_wm_lms.py   the one-shot migration from wm-lms and the renderer
tools/tests/              the tools' unit tests
```

**Keys.** Lowercase letters, digits, dots and hyphens. Shared lessons use their library or domain module id
(`core-git.01`, `gh-actions.07`); a course's own lessons are `<course-slug>.NN` (`git-for-beginners.03`). Labs are
`<course-slug>.<NN-K>` (section NN, K-th lab) for generated courses and `azure-foundation.<name>` for Azure.
A key never changes once a course uses it; reordering a course only reorders keys. A course slug can't be a
module id (`core-git`, `gh-actions`), or its own lesson keys would collide with the module's.

**meta.json of a lesson.** `title` and `minutes`; `brief` is what the video must teach (`after` is the goal: what
the learner can do after it; `covers`, `show`, `exam` domain tags, `analogy`); `shared` is true for library and
domain lessons meant for several courses; `first_course`, `model`, `generated` and `youtube_source` record who
wrote it. **`used_by` is derived** from the course files: don't edit it by hand, run `python3 tools/validate.py --fix`.
`missing` says why a file is absent (the Azure Foundation lessons' reading text is only in the LMS database).

**A course file.** `importer` says which LMS script loads it: `outline-bundle` (the generated courses, through
`build-bundle`) or `azure-foundation` (through `build-azure`). Each section lists:

```yaml
- title: Branches and merging
  lessons:
  - core-git.04                 # the lesson as its meta.json describes it
  - key: core-git.05            # ...or with this course's own differences only (not its length: see below)
    exam: [D2]
  - git-for-beginners.07
  labs:
  - key: git-for-beginners.03-1
    after_lesson: 2             # the lab comes right after the 2nd lesson of the section
  quiz:
    file: quizzes/03.json       # under courses/<slug>/
    focus: [ ...10 things the quiz checks... ]
```

A field set to `null` in a lesson entry removes it for this course. A course can't change the `title` of a written
lesson (one with `lesson.md` or `video.json`): the title is the one its video says.

**One lesson, many courses** (P10-12, owner 19 Dec). On the site a lesson key is one lesson, linked from every
course that lists it: one video, one Hindi track, one fix. So a course can't change the length of a shared lesson
(meta.json `shared`, or listed by more than one course): its `minutes` are always its meta.json's. The validator
warns about a `minutes` override on a shared lesson, and the outline and `build-bundle` ignore it. (The 15 such
overrides, on 11 lessons in 5 courses, were removed on 19 Dec; each was one minute off.) The brief fields
(`after`, `covers`, `show`, `exam`, `analogy`) can still differ per course: they only steer the generator. Labs are
per course (`<slug>.<NN-K>`), so they aren't shared. A lesson recorded in a published
course that isn't in the library yet is written out in full with `kind: recorded` and `reuse_from`.

## Add a lesson or a course

- **A course is mostly a list of keys.** Copy a course file, set `slug`, `title`, `page`, and list the sections
  with the lesson keys you want (`ls lessons/`, or search titles: `grep -l "Pull requests" lessons/*/meta.json`).
  Only lessons that don't exist yet need writing.
- **Write the missing lessons, quizzes and labs with the generator**, which plans keys, writes lessons once and
  reuses the shared ones: `python3 -m tools.curriculum outline <slug>` (a new course from
  `generator/inputs/catalog-plan.json`), then `content <slug>`. Add `--dry-run` first to see the prompts and cost.
  A course can be planned before it is written: the validator counts unwritten lessons, it doesn't fail on them.
- **Re-planning a course** (`outline --force`, `from-sample --force`) is safe for written work: lessons and labs
  keep their keys when their titles match the existing course file, new ones get unused keys, and the generator
  refuses a plan that would retitle a written lesson, re-plan a lab that has a guide, or reuse a shared lesson
  number that already holds another lesson. Lessons and labs a re-plan drops are reported; their folders stay.
- **`content --force`** rewrites only lessons this course owns (no other course wrote or uses them). To rewrite a
  lesson another course shares, name it: `--only core-git.01 --force`. Lessons kept from another source (meta.json
  `missing`, the Azure Foundation lessons) are never generated.
- **By hand:** make `lessons/<key>/` with `lesson.md` (first line `# <title>`) and `meta.json` (copy one and change
  `key`, `title`, `minutes`, `brief`), add a `video.json` when there is a script, list the key in a course, then run
  the validator. A lab is `labs/<key>/guide.md` plus `meta.json`, listed under a section's `labs`.
- Open a pull request; CI must be green before merging.

## Run the tools and tests

```bash
pip install -r tools/curriculum/requirements.txt
git clone https://github.com/webmagicinformatica/wm-course-renderer .renderer   # public; or set RENDERER_DIR

python3 tools/validate.py --renderer .renderer                # the whole library, with the summary
python3 tools/validate.py --fix                               # rewrite derived data (used_by)
python3 -m unittest discover -s tools/tests -t .              # unit tests (no API calls)

python3 -m tools.curriculum build-bundle git-for-beginners   # -> build/bundles/git-for-beginners.json
python3 -m tools.curriculum build-azure                       # -> build/azure_foundation/{page,labs,quizzes}.json
python3 -m tools.curriculum check <slug>                      # the generator's checks on what is written
python3 -m tools.curriculum report <slug>                     # courses/<slug>/reports/REPORT.md
python3 -m tools.curriculum content <slug> --dry-run          # prompts and a cost estimate, no API call
```

The generator reads the Anthropic key only from the `ANTHROPIC_API_KEY` environment variable. Never put a key
in a file, a commit or a chat.

During the move (until wm-lms drops its copy, P10-11), two more checks compare with wm-lms:

```bash
python3 tools/check_bundles.py --lms ../wm-lms               # Azure files equal wm-lms's (outline courses differ since P10-05)
python3 tools/migrate_from_wm_lms.py --lms ../wm-lms --renderer ../wm-course-renderer --force   # re-sync
WM_LMS_DIR=../wm-lms python3 -m unittest tools.tests.test_library   # both, as tests
```

The migration rewrites `lessons/`, `labs/`, `courses/`, `state/` and `generator/inputs/` from the sources, so
re-run it only while wm-lms is still the master copy. It needs `--force` to write into this repository (without
it, use `--out DIR`), and refuses a library holding a course wm-lms doesn't have unless `--force` is given twice.

## Write a course with the Claude API (Curriculum workflow)

`.github/workflows/curriculum.yml` (**Curriculum**, wm-lms P10-09) runs the generator in GitHub Actions with the
Actions secret **`ANTHROPIC_API_KEY`**. Run it by hand (Actions → Curriculum → Run workflow) on the branch that holds
the course file:

- `course`: the slug; `stage`: `content` (lessons, quizzes, labs), `outline` (a new course from the catalog plan) or
  `check` (no API); `only` and `force` as on the command line; `batch` (on by default) uses the Message Batches API.
- `mode: dry-run` (the default) writes the prompts and prints a cost estimate in the run summary, without an API call.
- `mode: write` calls the API, then commits whatever it finished to the same branch, also when some items failed,
  and opens a pull request into `main` if there is none (Settings → Actions → General must allow GitHub Actions to
  create pull requests). Re-running skips finished items, so a stopped run loses only the items in flight. The pull
  request's dry-run import shows what the site would get; merging imports the course as Coming soon.
- The key reaches only the generator step; the renderer's validator never sees it.

**Exam guides.** An exam-prep course can carry the official guide, transcribed into
`generator/inputs/exam-guides/<slug>.md`. The generator puts it into the writer's cached course context and the
outline prompt, so lessons use the guide's product names and objectives. **Hand-planned outlines** live in
`generator/inputs/outlines/<slug>.py`: running one writes the course file and the lesson and lab meta files through
the same `save_outline` the outline stage uses.

### Mock-test packs (stage `mock`)

A certification's practice exams in wm-lms's format (wm-lms `docs/mock-tests.md`). Hand-write the pack spec
`generator/inputs/mock-tests/<course-slug>.json` from the official exam guide: certification slug, exam code,
duration, `certification` facts, exam titles, domains with weights and `per_exam` question counts, allowed
reference hosts and a fallback reference. Optional: `reference_sources` (a sentence naming the official sources, added to
each domain prompt) and `link_courses` (course slugs copied into the pack; wm-lms `import_mock_tests` links them to
the certification, adding a missing link and never removing one). Leave out what the exam provider doesn't publish (for example
`pass_percent`). Then run **Curriculum** with stage `mock` (dry-run first). It makes one live call per domain and
exam; each exam sees the earlier exams' questions so it doesn't repeat them. It checks counts, options, answer
positions and reference hosts, retries a failing call once, shuffles options, drops reference links that don't
load, and writes `mock-tests/<cert-slug>.json` plus `mock-tests/reports/`. Get an independent review, then copy the
file to wm-lms `backend/app/scripts/data/mock_tests/` and import it there (`import_mock_tests`).

## Load courses into the site

`.github/workflows/import.yml` posts each course's bundle to the site's content library API
(`/api/content-library/courses/<slug>/import`) with the Actions secret **`LMS_CONTENT_TOKEN`** (make it in the site:
Admin → Settings → Integrations → Content import).

- **Pull request** touching `courses/`, `lessons/` or `labs/`: a dry run of the courses it affects (a lesson counts
  for every course that lists it). Nothing changes on the site; the run's summary shows what would.
- **Merge to `main`**: the real import of every course (a queued run can stand in for several merges, so it
  loads them all; an unchanged Coming-soon course doesn't change).
- **Manual run** (Actions → Import to the site): any courses or `all`, dry run or import, and replace (below).

The site lets this token **create new courses (as Coming soon), update Coming-soon ones, and update published ones
in place only** (owner, 19 Dec: nothing is ever removed from a live course and learner progress stays; a removal
is a manual admin job). A draft or archived course is reported as *skipped* and stays as it is. Outline courses
send their `build-bundle`; Azure Foundation sends the three `build-azure` files (labs missing from them stay on the
site; icons and the cover aren't sent). Locally:

```bash
LMS_CONTENT_TOKEN=... python3 -m tools.lms_import --courses git-for-beginners           # dry run
LMS_CONTENT_TOKEN=... python3 -m tools.lms_import --changed origin/main HEAD              # what a PR checks
```

**Replace** (manual runs only, off by default): an import adds and updates, and leaves sections the bundle no
longer has in place. To remove them from a **Coming-soon** course (old placeholder lessons), run the workflow by
hand with `replace` ticked for exactly one course (never `all`; locally `--courses <slug> --replace`). Dry run it
first: the site refuses a replace when learner records (progress, bookmarks, notes, quiz attempts and so on) point
at what it would remove, and the summary says which; a refused replace fails the run. `clear_progress` (with
replace) backs up and deletes learner lesson progress on the removed lessons: that is learner data, so ask the
owner first. Pull requests and merges never replace.

A dry run's lesson ids were rolled back: never store them. If a real import answers 524 (the site took over
100 s), it may still have finished: check the course before running it again.

### Product logos in videos

The renderer shows the real, official logo of a product (from its library of 430 files in
`assets/logos/`, wm-lms P10-45) on title cards, bullets that start with or bold a product, and diagram and compare
nodes. Nothing is drawn. When writing a `video.json`, name products exactly ("Amazon S3", "Cloud Run"), one product
per diagram node. `"icon": "<key>"` on a scene or the job, or `[icon:<key>]` in an item, picks a logo by hand;
`"none"` turns one off. Keys are in the renderer's `assets/logos/index.json`; an unknown key fails `validate-jobs`, so
`tools/validate.py --renderer` catches it. Quiz, code and recap scenes get no logo. The full rules are in the
renderer's `docs/script-guide.md` ("Product logos"), which the generator prompt already includes.

## Send video scripts to the renderer

`.github/workflows/renderer-sync.yml` (**Sync to renderer**, wm-lms P10-13) turns each lesson's `video.json` and
`video.hi.json` into job files in the public renderer, `webmagicinformatica/wm-course-renderer`, and opens or
updates one pull request there. Merging it queues the videos for the renderer's daily run. No job file is written by
hand any more (`assign-ids` is gone).

- **When:** after every successful *Import to the site* on `main` (all courses), when the sync itself changes on
  `main`, and by hand (Actions → Sync to renderer: any courses or `all`; tick `hold` to hold new jobs).
- **What it writes** (`tools/renderer_sync.py`): it asks the site for each course's lesson ids and what each lesson
  already has (`GET /api/content-library/courses/<slug>/ids`), then writes the renderer's layout as it is:
  `jobs/<slug>/<nnn>-<lesson_id>.json` (the English job: `video.json` with this course's fields, YouTube text and
  the lesson id, through `jobfile.retarget()`) and `<nnn>-<lesson_id>.hi.json` (the Hindi script with the lesson
  id). `<nnn>` is the lesson's place in the course; a reordered course renames its files.
  - A lesson **with no video** gets both files. A lesson whose English video is the pipeline's own, **with no Hindi
    track**, gets its Hindi file (the site takes a Hindi track only next to the pipeline's own video). A lesson that
    has its videos gets nothing, and its existing files are left alone.
  - **No video names a course (owner, 22 Dec 2026, wm-lms P10-41):** every English job gets `course_title: ""`
    (the renderer also ignores it), so the title card shows no course and the video closes with "See you in the
    next lesson". One lesson's video plays in every course that lists it; the lesson page shows the course.
  - **One job per lesson:** a lesson id has one English job in the whole renderer (its `validate-jobs` refuses two).
    A shared lesson that another course's folder already holds stays there; its Hindi file goes next to it.
  - An existing file keeps its `"hold"` as it is (released by deleting it or setting `false`); `hold` on a manual
    run puts `"hold": true` in new files only. A sample job in a `_` folder with the same lesson id blocks the lesson
    (reported), since the renderer allows one job per id. A course's
    slug is added to `jobs/order.txt` with its first job.
  - Unchanged scripts write nothing, so no pull request. An open sync pull request (a `content-sync/` branch) is
    brought up to date with `main` and updated rather than a second one opened; nothing is ever force-pushed.
  - The renderer's `validate-jobs` checks the whole tree, and `--strict` the files written. A problem fails the
    run and nothing is proposed.
- **Lab walkthroughs (wm-lms LV-04):** a lab with a `video.json` (`"kind": "lab"`, a `lab_title` equal to its
  meta title without "Lab: ", no course fields, no YouTube block) gets `jobs/<slug>/lab-<nn>-<lab_id>.json` (and
  `.hi.json`), `<nn>` being its place among the course's labs, only if the site's `lab_videos` says the lab has no
  video (or, for Hindi, only the pipeline's own English one). The renderer uploads it to the lab
  (`/api/video-pipeline/labs/...`), never to YouTube. Write one only once the lab's guide is `pass` or `fixed` in
  wm-lms `docs/testing/lab-test-results.json`, from the fixed guide on `main`. The pack carries the labs' `meta.json`
  and video scripts only, never their guides.
- **Claims (until wm-lms P10-20):** the site accepts a video upload only for a lesson with a live claim (7 days).
  The summary lists new jobs whose lessons have none; after merging the renderer pull request, run wm-lms Actions
  → *Run a course setup script* → `claim_video_lessons` with the course slug.
- **Secrets:** `LMS_CONTENT_TOKEN` (reads the ids) and `RENDERER_TOKEN` (a fine-grained token with contents and
  pull requests read/write on `wm-course-renderer` only). The renderer is public, and whoever can push to it
  controls the code `validate-jobs` runs, so that code runs only in a job with no secret and no token permissions.
  Three jobs: **ids** (trusted: reads the ids, finds the open sync pull request, and packs only what the sync reads:
  the tools, the course files and the chosen courses' lesson `meta.json` and scripts, `--pack`); **sync** (no
  secrets, `permissions: {}`, plain clones, no caches: writes the job files, runs `validate-jobs` with nothing but
  `PATH`, and hands the files over, `--export`); **publish** (`RENDERER_TOKEN`: re-checks the pull request, runs no
  renderer code and no git hooks, and copies only job files and `jobs/order.txt` into a fresh clone, `--apply`;
  symlinks are refused). Job files and the pull request text hold lesson content, keys, ids and counts only; the
  claims note stays in the private run's summary.
- **A conflicting pull request:** if `main` no longer merges into the open sync branch, a new branch starts from
  `main`, its pull request says which one it replaces, and the old one is closed.
- **Locally**, into your own renderer checkout:

```bash
LMS_CONTENT_TOKEN=... python3 -m tools.renderer_sync --renderer ../wm-course-renderer --courses linux-for-beginners
LMS_CONTENT_TOKEN=... python3 -m tools.renderer_sync --all --fetch-ids ids.json             # only read the ids
python3 -m tools.renderer_sync --renderer ../wm-course-renderer --all --ids-file ids.json   # from saved ids
```

A re-render of a lesson that already has its video isn't done here: the renderer never redoes a lesson in its
`state/published.json`, and the site keeps a video once it is 3 days old (wm-lms P10-20 adds a `rerender` input).

## Not in the library yet

- **Courses that exist only in the LMS database** (published, with recorded videos, no source files):
  aws-foundation, docker-zero-to-pro, ai-for-beginners, ai-builder, ai-at-work-prompting-for-professionals.
  Their lesson titles are in `generator/inputs/courses/<slug>.json` and `published-lessons.json`; three generated
  courses link one Docker lesson from docker-zero-to-pro as a `kind: recorded` entry.
- **Coming-soon courses with old imported lessons in the LMS** (titles only in `generator/inputs/courses/`, to be
  rewritten by the generator): ansible-for-beginners, aws-certified-cloud-practitioner,
  aws-certified-developer-associate, aws-certified-solutions-architect-associate, aws-certified-sysops-administrator,
  aws-cloud-practitioner-clf-c02-prep, azure-fundamentals-az-900-prep,
  designing-and-implementing-microsoft-devops-solutions, google-cloud-associate-cloud-engineer,
  google-cloud-digital-leader, google-cloud-professional-cloud-architect, hashicorp-certified-terraform-associate,
  intro-to-python, kubernetes-essentials-cka-ckad, kubernetes-for-beginners, linux-for-beginners,
  microsoft-azure-architect-design, microsoft-azure-fundamentals, microsoft-azure-security-technologies,
  microsoft-certified-azure-administrator-associate, microsoft-certified-azure-developer-associate,
  terraform-associate-004-prep, terraform-for-beginners.
- **Planned courses with no content yet:** the rest of `generator/inputs/catalog-plan.json`.
- **Azure Foundation reading text:** its 42 lessons have scripts (English and Hindi) but their lesson-page text is
  only in the LMS database. Their `minutes` are estimated from the narration (`minutes_estimated`).
- **Lab title and end cards** (`labs/azure-foundation/*/cards.js` in the renderer) are code and stay there until
  cards are generated from lab data (10g).

## Follow-ups

- **The Curriculum workflow** (wm-lms `.github/workflows/curriculum.yml`, which runs the generator on the API and
  opens a PR) is not ported yet. It needs this repository's Actions secret `ANTHROPIC_API_KEY`, which only the owner
  can add (Settings → Secrets and variables → Actions). Until then, run the generator locally.
- P10-11: loading into the LMS from here is built (above); wm-lms drops its copies once the token is set and the
  first imports have run.
- **P10-12 (done 19 Dec): a shared key is one LMS lesson.** The site's importer links the lesson that holds a key
  from every course whose bundle lists it, and merged the keyless copies earlier imports made (it keeps the copy
  with a video; learner records or a video on both sides leave a copy as it is, and a published course loses no
  rows). `state/lms-ids.json` can now hold one id per key. Lengths: see "One lesson, many courses" above.
