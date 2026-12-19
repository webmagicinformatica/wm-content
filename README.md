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
courses/<slug>.yaml       a course: page copy, tools, and ordered sections of lesson keys, lab keys and the quiz
courses/<slug>/quizzes/   the course's section quizzes (NN.json)
courses/<slug>/reports/   generator reports: REPORT.md, usage.json (tokens and cost), failures.json, batch.json
courses/azure-foundation/icons/   Azure service icons for the course's tools
state/lms-ids.json        deployment data: the LMS lesson id of each key, per course (not content)
generator/inputs/         the generator's working files: library.json, catalog-plan.json, published lessons,
                          approved samples and old course dumps (courses/*.json)
tools/curriculum/         the course generator (Claude API), build-bundle and build-azure
tools/validate.py         checks the whole library and prints a summary (CI runs it)
tools/check_bundles.py    proves the library rebuilds what wm-lms holds today (during the move)
tools/migrate_from_wm_lms.py   the one-shot migration from wm-lms and the renderer
tools/tests/              the tools' unit tests
```

**Keys.** Lowercase letters, digits, dots and hyphens. Shared lessons use their library or domain module id
(`core-git.01`, `gh-actions.07`); a course's own lessons are `<course-slug>.NN` (`git-for-beginners.03`). Labs are
`<course-slug>.<NN-K>` (section NN, K-th lab) for generated courses and `azure-foundation.<name>` for Azure.
A key never changes once a course uses it; reordering a course only reorders keys.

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
  - key: core-git.05            # ...or with this course's own differences only
    minutes: 7
    exam: [D2]
  - git-for-beginners.07
  labs:
  - key: git-for-beginners.03-1
    after_lesson: 2             # the lab comes right after the 2nd lesson of the section
  quiz:
    file: quizzes/03.json       # under courses/<slug>/
    focus: [ ...10 things the quiz checks... ]
```

A field set to `null` in a lesson entry removes it for this course. A lesson recorded in a published course that
isn't in the library yet is written out in full with `kind: recorded` and `reuse_from`.

## Add a lesson or a course

- **A course is mostly a list of keys.** Copy a course file, set `slug`, `title`, `page`, and list the sections
  with the lesson keys you want (`ls lessons/`, or search titles: `grep -l "Pull requests" lessons/*/meta.json`).
  Only lessons that don't exist yet need writing.
- **Write the missing lessons, quizzes and labs with the generator**, which plans keys, writes lessons once and
  reuses the shared ones: `python3 -m tools.curriculum outline <slug>` (a new course from
  `generator/inputs/catalog-plan.json`), then `content <slug>`. Add `--dry-run` first to see the prompts and cost.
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
python3 tools/check_bundles.py --lms ../wm-lms               # bundles and Azure files equal wm-lms's
python3 tools/migrate_from_wm_lms.py --lms ../wm-lms --renderer ../wm-course-renderer   # re-migrate
WM_LMS_DIR=../wm-lms python3 -m unittest tools.tests.test_library   # both, as tests
```

The migration rewrites `lessons/`, `labs/`, `courses/`, `state/` and `generator/inputs/` from the sources, so
re-run it only while wm-lms is still the master copy.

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
- `assign-ids` (held renderer jobs per course) is dropped: P10-13 syncs `video.json` to the renderer as
  `jobs/lessons/<key>.json` with the LMS id from `state/lms-ids.json`. `wave.py` (which drove wm-lms workflows) is
  dropped too.
- P10-11 loads courses into the LMS from here (admin import API and a workflow) and removes the copies in wm-lms.
- P10-12 makes a shared key one LMS lesson; `state/lms-ids.json` then has one id per key.
