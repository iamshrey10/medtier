# Seed data

Hand-checked facts the app shows. Each entry has a `source_url` and a `last_verified_at` date, and the app shows both next to the fact. A test fails if either is missing, so nothing can be added without a source.

`care_facts.json` holds one fact per entry: a `key`, a free-form `value`, the `source_label` and `source_url` it came from, and the date it was last checked against that source. When a number changes, update the value and the date together.
