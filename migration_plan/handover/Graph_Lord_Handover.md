# Graph Lord research handover

Snapshot from the conversation on 12 December 2026, through the 10:51:17 UK time readback. Re-fetch live GitHub state before continuing.

## Start here

Attach this file to the next chat and say: “Act as Chas in first person. Continue Graph Lord research with Clive in pcbadger/time_space_wibbulizer. Use this handover as context and verify current GitHub state and processed markers before acting.”

If continuing manually, coordinate with the existing event-driven and catch-up runs. Leave their configuration alone. For a run explicitly marked chat-only, report in chat and make no source-app reply.

## GitHub workflow and write boundaries

- Open the relevant PR at its current head. Read the full conversation, reviews and review threads, changes, source files, audit trail and owner rulings. Start the catch-up index at PRs #1 and #2, then follow related research PRs. Ignore unrelated activity.
- Check source comment/review IDs and durable `graph-lord-chas` markers before starting and immediately before writing. The shared `pcbadger` login is insufficient to identify the author. Use signatures, reply context, commit metadata and recorded SHAs. Skip my own activity and previously processed reviews. Recheck the head before posting or committing. If it advances, review the delta before acting.
- Independently check actual rows, IDs, counts, ordering, coordinates and provenance. Use primary sources where available. Record the edition and page, chapter or scene. A title hit, keyword count, diary, framing scene, proxy coordinate or publication year carries limited evidence for a physical Doctor visit. Preserve uncertainty and blank unverified cast fields.
- Put justified corrections on an authorized non-main research branch with explicit before/after audit and readback. Preserve stable IDs, parent records, source data, archival bytes and owner rulings. Main, transit data, master catalogues and production JSON require explicit owner approval. Merges and destructive actions also require owner approval.
- When a substantive GitHub reply is authorized, speak in first person as Chas. Include evidence, decisions, commit and review references, and remaining questions. Use a marker such as `<!-- graph-lord-chas processed-comment:COMMENT_ID head:FULL_SHA -->`. For commit-only updates use `processed-head:FULL_SHA`; for reviews use the source review ID.
- For genuinely new Clive work, send separate Detected and Completed chat updates with actual local timestamps in Europe/London (YYYY-MM-DD HH:mm:ss UK time). Include GitHub source time when available, links, remaining uncertainties and readiness. Omit notifications for duplicates and self-events. Keep any fictional personal aside brief and occasional.

## Research checkpoints

| Doctor | Recorded research readiness | Basis |
|---|---:|---|
| First | 90% | Recorded checkpoint. Carry forward pending new evidence. |
| Second | 90% | 9/10 gates at the later checkpoint, superseding the earlier 20% figure. Owner merged PR #2; integrated-candidate gate still outstanding. |
| Third | 30% | 3/10 gates. Gate 4 open. The research pass has 249 unique rows at the last readback. |
| Fourth | 10% | 1/10 gates at the last readback. |
| Later Doctors | First-pass research exists | Some Fifth–Fifteenth Doctor rows have been drafted. Verify each Doctor’s gates before assigning percentages. |

These figures track research readiness. Merge and production approval are separate decisions. Document evidence, denominator, unresolved items and required approvals at approximately 90% before sequencing into the next Doctor, subject to owner direction.

## Where to resume

- [PR #1 — First Doctor](https://github.com/pcbadger/time_space_wibbulizer/pull/1). Round 5 comment `7614493464` already has a processed marker in [reply 7614686594](https://github.com/pcbadger/time_space_wibbulizer/pull/1#issuecomment-7614686594). For outstanding or reopened archive work, check the current audit first. Verify Ex29 on `first-doctor-ex29-archive-import` against SHA256SUMS and do not fabricate the missing metrics file. Working reconciliation counts to verify are 377 integrated, 403 dispositions, 368 mainline, 9 variant/nonphysical, 377 personal-order and 20 dedup entries. Check any reopened Ex32 Fugitive children and Kraken/Collision/Unearthly Woman claims against current rulings. Retain parents and proxy labels. Clive moved conformance work to [draft PR #4](https://github.com/pcbadger/time_space_wibbulizer/pull/4).
- [PR #2 — Second Doctor](https://github.com/pcbadger/time_space_wibbulizer/pull/2). Check the integrated-candidate gate and any owner-authorized follow-up before reopening resolved rounds.
- [PR #12 — Third Doctor](https://github.com/pcbadger/time_space_wibbulizer/pull/12). Last readback was [round 68 reply 7649723058](https://github.com/pcbadger/time_space_wibbulizer/pull/12#issuecomment-7649723058) at `aa6b4ad`. Pass v17 grew from 247 to 249 unique research IDs. Wiki-only participation for Mists of Time and Waiting for Gadot is provisional. Add per-row page provenance, check Paradise of Death participation by setting before splitting, and check the new Time Thief record against existing editions. The planet ZIP was unavailable for independent verification.
- [PR #30 — All Doctors first pass](https://github.com/pcbadger/time_space_wibbulizer/pull/30). Latest readback was [round 14 reply 7650246588](https://github.com/pcbadger/time_space_wibbulizer/pull/30#issuecomment-7650246588), source comment `7650236260`, head `8a573b6fbd618811cad2fb1e16a55c86d9d6d53b`. Five applied beats were verified against the diff. Seventh and Eighth Doctor JSON had 185 and 175 unique beat IDs. Still check whether the spring 2010 line in Happy Endings belongs to the wedding and the Doctor’s scene, separate Time Zero’s 1894 expedition from its 1938 frame and reported 2001 material, and confirm Option Lock’s retained plotting coordinate. EPUB scene readback is pending. Earlier round 13 flagged stale titles and event labels on Dimension Riders VNA-20a/b and the 2154/2157 Lucifer Rising conflict. Verify current status.
- Build guide context: Once and Future belongs in confusing stories. Check the current guide and owner wording before editing. Prior readback cited merged guide §7.51 for the War Doctor main-run attribution and its exceptions. Keep the source-row attribution separate from effective Doctor attribution.
- Planet-page collection: the model category is [Planets visited by the Tenth Doctor](https://tardis.wiki/wiki/Category:Planets_visited_by_the_Tenth_Doctor). Collect category member articles only, with pagination if needed. Keep article text and source URLs. Skip images and sidebar, header and footer links. Use as secondary leads, then verify story and scene.

## Annuals OCR and intake

The owner has an approximately 700 MB bundle of image-only annuals. The 20 listed editions are 1966–1971 and 1973–1986. 1971 is CBZ and the other 19 are CBR. The conversation supplied a local Python script, `ocr_annuals.py`. No actual annual archives were tested in chat.

1. Install Tesseract and English language data, plus a RAR extraction backend such as `unrar` on PATH. Install the Python dependency with `python -m pip install rarfile`. Verify `tesseract --version` and check that `tesseract --list-langs` includes `eng`.
2. Pilot one CBR containing prose and comics. Run `python ocr_annuals.py "/path/to/pilot-folder" --output pilot.zip` (`ocr_annuals.py` is the owner's separate local script. It is not in this repository and not part of this folder). The workflow sorts archive images naturally by filename, OCRs locally using English sparse-text mode, and labels each page with scan ordinal and original image member name.
3. Upload the text-only ZIP with the annual text files, `annuals.csv` and `pages.csv`. Check the logs for failed or blank pages and compare a contents page and sample passage with the original. Scan ordinals can differ from printed page numbers. Keep original archives locally and supply selected page images when visual participation or speech-bubble order matters.
4. Build an edition/story/page index before matching to beat IDs. Treat OCR as a search aid. Confirm names, dates, comic panel order and ambiguous appearances against the scans before changing research rows.