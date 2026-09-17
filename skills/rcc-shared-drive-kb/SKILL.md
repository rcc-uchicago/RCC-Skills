---
name: rcc-shared-drive-kb
description: >-
  Look up internal RCC staff knowledge in the RCC computational-scientist team
  Google shared drive: internal SOPs and runbooks, Midway known-issue logs,
  knowledge transfers, per-service notes (Open OnDemand, MidwayR/SDE, the cluster
  partnership program, VisLab, GIS, quantum, AI team), ticket reference material,
  workshop decks, team meeting notes. Use when a question is about internal RCC
  practice, history, or a document the team wrote, and the live CLI plus the
  public RCC docs have not answered it. Secondary source only: never use it for
  live cluster state, and prefer docs.rcc.uchicago.edu for anything a user could
  read for themselves.
---

# RCC internal knowledge base (team shared drive)

The computational-scientist team's Google shared drive, read through `rclone` and the Google
Drive connector. It holds what the public docs do not: internal procedures, per-service
runbooks, known-issue logs, and the team's own write-ups.

**Read-only.** Never upload, edit, rename, move, or trash anything in this drive while
answering a question.

**Order of preference.** Live CLI, then the public RCC docs, then this drive, then the general
web. Most questions never reach it: use it when the answer is internal practice rather than
documented behavior.

## Is it configured?

```bash
rclone listremotes 2>/dev/null | grep -qx 'gdrive:' \
  && rclone backend drives gdrive: 2>/dev/null \
  || echo "no gdrive remote: skip this source"
```

The second command prints the shared drive the remote is pinned to (`id` and `name`), which is
how you confirm you are searching the team drive and not someone's personal Drive. If the
remote is missing, answer from the CLI and the public docs and say the internal drive was not
consulted. Every `rclone` call also prints a client_id deprecation notice on stderr, so
`2>/dev/null` keeps it out of the parse.

## 1. Search, scoped to that drive

```bash
rclone backend query gdrive: "fullText contains 'open ondemand'" 2>/dev/null \
  | python3 -c 'import json,sys;[print(f["id"],"|",f["name"]) for f in (json.load(sys.stdin) or [])]'
```

- `name contains '...'` searches titles, `mimeType = '...'` filters kind; combine with `and`,
  `or`, `not`.
- Raw output is verbose JSON (every export link of every hit), so always trim it to id + name.
- No hit prints `null`. That is an empty result, not a failure.
- This query cannot reach outside the remote's drive, which is the point. The Drive connector's
  `search_files` is unscoped and returns hits from every drive the account can see, so check
  `parentId` on anything it gives you.

## 2. Browse

```bash
rclone lsf gdrive: --max-depth 1 2>/dev/null          # top-level folders
rclone lsjson "gdrive:<folder>" 2>/dev/null \
  | python3 -c 'import json,sys;[print(d["ID"],"|",d["MimeType"],"|",d["Path"]) for d in json.load(sys.stdin)]'
```

Never run a full recursive listing: `rclone lsf gdrive: -R` reached 89,050 files in five minutes
without finishing. Search, or descend one level at a time. Folder names say what they hold, so
one listing of the top level is usually enough to pick the right branch. Any README at the root
may describe an older layout than the folders actually present, so trust the live listing.

## 3. Read

| What | How |
|---|---|
| Google Doc, Sheet, Slides, `.docx`, `.pptx`, `.xlsx`, `.pdf`, images | Drive connector `read_file_content` with the file `id` from step 1 or 2: returns text, no download |
| native Google Doc, as text | `rclone cat --drive-export-formats txt "gdrive:<path>.txt" 2>/dev/null` |
| native Google Sheet, as data | `rclone cat --drive-export-formats csv "gdrive:<path>.csv" 2>/dev/null` |
| a genuine binary (real `.pptx`, `.pdf`, media) | `rclone copy "gdrive:<path>" "$scratch/" 2>/dev/null`, read it locally, leave no copy in the project |

- `read_file_content` needs a real file ID: take it from a listing or a search, never guess one.
- `rclone` labels a native Google file with its **export** extension, so a `.docx` in a listing
  may actually be a Google Doc. That is why the export recipes swap the extension to `.txt` or
  `.csv` together with a matching `--drive-export-formats`.
- A name whose real Drive form contains a slash shows up with a fullwidth `／` instead. Copy the
  name out of `lsf` output and quote the path.

## Answering from it

- **The public doc wins.** If `docs.rcc.uchicago.edu` covers the point, cite the doc and skip
  the drive.
- **Staff-only content stays internal.** Summarize the operative fact; do not paste meeting
  notes, personnel or student information, ticket text, or a named colleague's opinion into a
  reply written for a user.
- **Say which document and how old it is** (title plus `modifiedTime` from the query, or
  `rclone lsl`): a runbook from two years ago can predate the current cluster.
- **It is not live state.** A known-issue log is a record, not the cluster: confirm anything
  checkable with `sinfo` / `squeue` / `scontrol` before stating it as current.
