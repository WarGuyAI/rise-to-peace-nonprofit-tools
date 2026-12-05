# Rise to Peace Nonprofit Tools

Small, free tools that help a small nonprofit keep its people records clean. No dependencies beyond Python 3.9+.

**Status:** DEMONSTRATION. Version 0.1.0, first released December 2026. It has 12 automated tests. It has not been used in production by any other organization.

## Problem

Volunteer and fellow lists get messy: blank fields, bad emails, the same person entered twice. Staff without engineers need a plain way to find those problems before an event, a mailing or a report.

## What it does

| Tool | Purpose |
|---|---|
| `validate` | Flags missing required fields and malformed emails, by row number |
| `normalize` | Cleans names, emails and phone numbers so they compare reliably |
| `dedupe` | Lists possible duplicate people and says why. It never merges or deletes anything |

Same email or phone counts as a strong match. Same name alone is weak and is left for a person to judge.

## Try it

```bash
python3 -m nonprofit_tools.cli check examples/people_sample.csv
```

Expected output (the sample file is fictional):

```
row 4: email: does not look like an email address
row 5: name: missing required value
rows 1 and 2: possible duplicate (strong): same email, same phone, same name
rows 3 and 6: possible duplicate (weak): same name

6 rows, 2 issues, 2 possible duplicates
```

Run the tests:

```bash
python3 -m unittest discover -s tests
```

## My role

Shah defined the problem from running Rise to Peace's recruitment and records, set the rules (report, never auto-merge or delete), and directed AI coding tools to write and test the code. The sample data is made up.

## Limits

- Name matching is exact after cleaning accents, case and spacing. It will miss nicknames and spelling variants.
- Phone handling assumes US numbers unless told otherwise.
- It reads CSV only.
- It checks a file you give it. It does not connect to any database or send any data anywhere.

## Roadmap

Fuzzy name matching, a volunteer-hours report, a simple Excel export. Contributions welcome. See CONTRIBUTING.md.

## License

MIT. See LICENSE.
