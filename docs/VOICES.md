# VOX-013 · Reading across institutions

Open a journal and choose **People & institutions**. Search for a person, region or institution. A name opens its dossier. Select the institution beside a role for other dated associations and related reading. Evidence links establish specific claims. A publication credit is distinct from employment. An affiliation does not transfer an institution’s opinions to the person.

**Vault** retains Study revisions and collection membership. Clear **Keep in Vault** in Study settings to bring a shortcut back. Source library search spans archived Studies.

Select **Regional Intelligence Journal v1** when creating a Study. The application provides the 27-slot layout on a clean installation. Identically named private saved layouts are retained. Assign a snapshot region in the currency and indicator editors and select existing sources. A layout contains no borrowed claims.

## Local contracts

Database schema 7 remains compatible. No SQL change is required. The versioned optional directory lives inside the existing regional pack. Old packs with no directory remain valid. Back up the database, media directory and custom web files before upgrading. The application backup command covers SQLite. Keep media separately. Restore with the application closed and use the matching media folder.

ToolBot journal-compose accepts an optional directory object with schema vox.directory/1, organizations keyed by stable ID, and an edges array. Each organization supplies name, purpose, scope and a public HTTPS url. Edges specify person, org, period, relation and url. Use distinct dated edges for historical roles. Repeated identical edges are ignored. Conflicts and unresolved IDs fail the transaction. Person profiles may include region, languages and works, an array of existing source IDs. Use the same canonical person ID across Studies. Review similar names manually. Language labels describe observed publications.

Use a saved Study revision when adding evidence. Preview before applying. To create a new journal via ToolBot provide study.template equal to Regional Intelligence Journal v1 and omit widgets. Store private material outside the Git working tree or in the ignored local folder. No automatic registration, collection or paid requests run on opening the directory.
