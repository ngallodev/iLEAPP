# Coverage TODO

Track uncovered files, hidden fields, and parser/report mismatches found during the latest backup review.

## Location and Maps
- [ ] Add parsers for Google app preference plists beyond `com.google.Maps.plist`.
- [ ] Review `com.google.Gmail.plist` for location-adjacent and account history fields.
- [ ] Review `com.google.Drive.plist` for sync, activity, and location-related metadata.
- [ ] Review `com.google.hangouts.plist` for history and account metadata.
- [ ] Review `com.google.ios.youtube.plist` for device/location-adjacent app metadata.
- [ ] Scan for additional Google caches or SQLite stores outside the current backup root.

## Hidden Or Not Displayed
- [ ] Audit artifacts that may already extract data into `device_info`, TSV, timeline, or report HTML but do not surface it prominently.
- [ ] Compare report output against parser code for any fields written to logs only.
- [ ] Check for columns present in source data but omitted from HTML tables or summary tabs.

## Recent Schema / Corruption Hardening
- [ ] Verify `tcc` handles optional `prompt_count` and `last_modified` columns across all TCC variants.
- [ ] Verify `applePodcasts` handles older `ZMTPODCAST` and `ZMTEPISODE` schemas without missing-column failures.
- [ ] Verify `calendarAll` handles both `conference_url` and `conference_url_detected`.
- [ ] Verify `cloudkitSharing` skips missing CloudKit blob columns cleanly.
- [ ] Verify `notes` gracefully handles missing folder joins and older note schemas.
- [ ] Verify `photos_migration` and photo artifacts fall back cleanly on malformed Photos databases.
- [ ] Verify `serialNumber` skips corrupted `consolidated.db` files without aborting the run.

## Follow-Up Review
- [ ] Re-run the latest backup after the above fixes and compare `Caught_Errors.html` against the new run.
- [ ] Add any newly discovered uncovered files or hidden fields here before patching them.

## Next Suggested Work
- [ ] Add a coverage report that lists files found but not parsed.
- [ ] Re-run a targeted artifact subset against the backup and summarize only the remaining errors.
- [ ] Add parsers for the Google Gmail, Google Drive, and Google Hangouts plist files next.
