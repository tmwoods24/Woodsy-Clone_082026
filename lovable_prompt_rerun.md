# Lovable prompt — "Edit & Rerun" a past memo job

Paste this into Lovable for the woodsy-ai frontend. This replaces the
previous plain one-click "Rerun" prompt — the backend now supports
returning to the New Memo form pre-filled with a past job's settings and
files, so the user can fix a typo or add a forgotten file before
resubmitting, instead of either re-typing everything or blindly repeating
the exact same run.

---

**Where it goes:** In the job history / past jobs view, add an "Edit &
Rerun" button/icon next to each completed job, alongside the existing
download/view actions.

**What it does on click:**

1. Call `GET {API_URL}/api/jobs/{job_id}/prefill` with credentials included
   (same auth pattern as other `/api/jobs` calls). Response shape:
   ```json
   {
     "job_id": "...",
     "company_name": "Tikal Industries",
     "model": "claude-sonnet-5",
     "memo_type": "ic_decision",
     "deal_context": "...",
     "check_size": "$50,000 follow-on",
     "template_id": "...",
     "output_mode": "full",
     "short_form_pages": 9,
     "files": [
       { "filename": "deck.pdf", "category": "company_materials" },
       { "filename": "cap_table.xlsx", "category": "diligence_research" }
     ],
     "files_available": true
   }
   ```
2. Navigate to the New Memo form (the normal upload/creation page) and
   pre-fill every field from the response: company name, model, memo type
   toggle, deal context, check size, template selection, output mode, and
   the page-count slider.
3. Pre-populate the file list with the `files` array — show each as an
   already-attached chip/row (filename + category), NOT as something that
   needs re-uploading. Each chip gets a remove ("×") control so the user can
   drop a file that shouldn't be included this time. The user can also add
   brand-new files the normal way (same file picker/dropzone as today),
   which get merged in alongside the carried-over ones.
4. If `files_available` is `false`, the original files are gone (this only
   happens for jobs uploaded before this feature shipped, or if they were
   deleted). Still pre-fill all the text fields, but show the file area
   empty with a note: *"Original files aren't available — please re-attach
   them."* The user re-uploads from scratch in that case; everything else
   stays pre-filled.
5. On submit, POST to `{API_URL}/api/jobs` **exactly like a normal new memo
   submission** (multipart form, same fields as today: `company_name`,
   `model`, `memo_type`, `deal_context`, `check_size`, `template_id`,
   `output_mode`, `short_form_pages`, `files`/`categories` for any newly
   added files), plus two additional fields:
   - `source_job_id`: the original job's id (from the prefill response).
   - `existing_files`: a JSON-stringified array of the carried-over chips
     the user *kept* (i.e. didn't remove) — each `{ "filename": "...",
     "category": "..." }`, exactly as received from `/prefill`. Omit any
     the user removed.
   Only include `source_job_id`/`existing_files` if there's at least one
   carried-over file still kept; if the user removed all of them and only
   added new ones, submit as a normal job (no need to send these fields).
6. The response and downstream handling (job_id, polling/progress view,
   error toasts for 400/403/413) are identical to a normal "Generate Memo"
   submission — no new handling needed there.

**Note:** founder/company LinkedIn URL fields are NOT returned by
`/prefill` (the backend doesn't persist them) — leave those blank on the
pre-filled form; if the user had entered them on the original run, they'll
need to retype them.

**Backend detail for reference (no frontend action needed):** the old
`POST /api/jobs/{job_id}/rerun` endpoint (silent one-click, no form) still
exists but is superseded by this flow — no need to wire it up.
