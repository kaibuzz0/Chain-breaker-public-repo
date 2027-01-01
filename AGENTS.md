# Working on the public Scripture Vault

Start with [README.md](README.md) for the public distribution and [CONTRIBUTING.md](CONTRIBUTING.md) for the branch and pull request workflow. Check the files at the revision you are changing. Some commands in [USAGE_GUIDE.md](USAGE_GUIDE.md) use a separate vault installation. A public example must run from a clean checkout with only its stated dependencies.

## Offline reading and preservation

For a reader or index change, begin with one passage the project is allowed to distribute. Carry its stable identifier, language, edition, translator or editor when known, tradition or canon, source, passage boundary, and rights statement through import, display and export. Mark unknown fields explicitly. A correction should refer back to the prior edition or record so an existing citation still resolves.

Display source wording, translation, editorial notes and devotional interpretation under distinct labels. Use synthetic annotations for tests. Keep personal notes local by default and export only the selected public material. A first useful check is to open an indexed passage offline, reopen it by its stable ID, and verify that a private note is absent from the public export.

## Check the public path

For the public passage reader, run the regression suite and the export/reopen example in [the usage guide](USAGE_GUIDE.md#public-offline-reader). The suite uses the bundled fictional edition and disposable notes databases. Verify that reading and exporting succeed with only the standard library.

```sh
python -m unittest discover -s tests -p test_passage_reader.py -v
```

From a disposable checkout root, run the affected public demo directly. For changes to the anchoring or mobile examples, use the following commands.

```sh
python demo_anchor.py --file README.md
python demo_mobile.py --mode light
```

Inspect each exit status and its output. [test_all.py](test_all.py) prints a final completion banner even if a child failed. The mobile demo simulates sync progress. A local run supports a claim about the demo. Claims about an operating node, independent retention, restoration or device performance require measurements from those systems.

For documentation changes, resolve example paths against the public tree and label dependencies on separately installed components. In the pull request, name the starting revision, changed paths, command and result, and the next check a maintainer can repeat. Keep private vault contents, user annotations and infrastructure details out of examples and reports.

## ESCAPE handoff

Apply ESCAPE Genesis Gateway V11.1 and ESCAPE Genesis Harmonic Engine to the checks below. For a reader change, choose a redistributable sample and name the edition, book, chapter and expected text. Open it through the documented public reading route from a clean temporary home. Reopen it offline and compare the display and provenance with the same input. Record the exact commit, public command, result and any reader path still missing evidence.
