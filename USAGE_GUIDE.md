# Usage Guide

How to use Chain-Breaker.

## Public offline reader

The [sample edition](examples/reading-room.json) contains two short paragraphs of original fictional prose. From the public checkout, list the passage IDs and open the first paragraph. Python 3.11 or later is sufficient.

```sh
python passage_reader.py list
python passage_reader.py show reading-room:1
```

To make a portable copy, choose a new output filename. The following commands write one passage and reopen it in a fresh process. The edition ID, revision, source, language, rights, passage ID and boundary travel with the text.

```sh
python passage_reader.py export reading-room:1 --output window-table.json
python passage_reader.py --edition window-table.json show reading-room:1
```

Export requires both the edition and the passage to declare that redistribution is permitted. Confirm the edition's actual rights before assigning that label. Unknown or restricted records remain available for local reading. The export contains only the selected passage and its public metadata.

### Keep a private note

Choose a new notes filename outside the checkout in an existing private directory. In Termux, use the app-private home directory. On POSIX systems the reader creates the file with owner-only access. Replace `PATH_TO_PRIVATE_NOTES` with its full filename. For the first command, enter your note on standard input and finish with Ctrl-D on Linux or Termux, or Ctrl-Z followed by Enter in Windows Command Prompt.

```sh
python passage_reader.py note reading-room:1 --notes "PATH_TO_PRIVATE_NOTES"
python passage_reader.py show reading-room:1 --notes "PATH_TO_PRIVATE_NOTES"
```

Saving another note for the same edition, revision and passage replaces that note. Ordinary reads and public exports work without the notes database. When preparing your own edition, follow the sample JSON and retain previously cited revisions. Use separate fields for source wording, translation, editorial notes and devotional interpretation.

## Full vault quick start

The commands below require the separately installed full vault and its `vault_cli.py` entry point.

```bash
# List documents
python vault_cli.py --list

# Find specific text
python vault_cli.py --find "josephus"

# Verify vault
python vault_cli.py --verify
```

## Commands

### View Library
```bash
python vault_cli.py --list              # All documents
python vault_cli.py --list --category   # By category
python vault_cli.py --info "doc_id"     # Specific doc
```

### Start Node
```bash
python -m scripture_vault.distributed.node.vault_node
```

### Network Status
```bash
python vault_cli.py --status
python vault_cli.py --network-stats
```

## Tips

- Backup your `anchors.json` regularly
- Keep 20% disk space free
- Use SSD for better performance
