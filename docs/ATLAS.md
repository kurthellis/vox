# The Intelligence Atlas · owner guide

Open Vox from Omni. The Newsroom remains the landing page. Choose a Study in the left rail. On narrow screens, open the menu first. Existing layouts stay as you left them.

## Four starting points in the owner's installation

* **Singapore** opens with the two prime ministers. Follow a headline to the passage, its explanation and prior assessments. Follow the domain to leave Vox and read the original. A short excerpt may only make sense in the surrounding text.
* **Southeast Asia** starts on the map. Choose Subject, then Asia and a subregion. A marker scrolls to its numbered record. Use the source link to inspect coverage. Switch to Combined for the Mandarin excerpt and English gloss.
* **AI and employment** compares a support desk with software maintenance. Look at the outcome measured before comparing results. Faster task completion alone cannot establish how many jobs will exist. The cloud describes a separate discussion sample.
* **London** separates a reported fare problem from an untested explanation. Compare the community reply with the linked transport manual. No official finding about the individual journey is available.

These are historical readings of selected evidence. The four boards live in the local research database. Public code and fresh installations include the reusable layouts. Private records, offline dictionaries and portraits are excluded from Git.

## Build a Study

1. Choose **New Study**. Select Country, Regional, Topic or Local, or copy the arrangement of an existing Study. A copy includes headings, order, width, density, axis, colors and collapse settings. It leaves out text, annotations, source selections, image choices and sample data. Review headings for private information before sharing a layout.
2. Import permitted material or open an existing source and choose **Link to Study**. The Who Said What widget prioritizes annotated passages and distinct speakers. Use its editor to filter by source, issue or date. Select a name for a profile. More statements reveals up to twelve at a time.
3. An exact excerpt reproduces the stored text, which may itself be a translation or an edited transcript. A statement can have a credited author and an unknown speaker. An uncertain identification carries a question mark. Only previously cached, credited portraits appear. Initials fill gaps. **Portrait credit** opens provenance.
4. Use **+ Place** to enter a hierarchy such as Asia > Japan > Tokyo > Shinjuku. Give it a scale, relationship, certainty and optionally decimal latitude and longitude. Attach it to the whole Study, a source or a passage. The passage determines the source if both are chosen. Use separate entries for publication, event, subject and observed community. Keep uncertain locations unplotted by choosing Unknown. Give a basis for confirmation in the note.
5. **Add widget** includes the geographic overview, a credited image from the local media catalogue, visible separators, editable text, questions and the Cultural Lexicon. Claim maps remain in the Maps tab. Choose a sample in an empty Public Pulse section. To construct a filtered cloud use Public Pulse → Add to Study.
6. Drag a heading or set its position and width in the widget menu. Choose Compact for a short scrolling panel or Expanded for full height. Pick a background and enable **Use custom background**. The minus button collapses a widget. Study settings offer typography and high contrast. The sidebar has light and dark themes. Pin Study changes sidebar order. Pin at the top changes widget order.
7. Each save records a new revision. The history clock can restore an arrangement while retaining source links. For a full backup use Workspace data or `python -m vox backup`. Close Vox before `python -m vox restore "path-to-backup.sqlite3"`. Restore checks database integrity and makes a rollback copy. Back up the separate media directory too.

## Reading unfamiliar words

Choose **+ Reading**. Enter the exact text of a name, place or expression, or select a statement and leave the original blank for its displayed excerpt. Use a specific language tag. Select **Look up offline** to fill empty fields. Preserve alternatives under Possible dictionary readings. Enter a verified reading separately and cite its basis. Save and switch modes above the board. **Annotations** lets you revise or remove entries. The source text stays intact.

* Japanese (`ja`) supports kana and optional romaji. Dictionary forms may include several possibilities. Check proper names, particles and long vowels in context. Japanese spelling-based romaji may spell a long vowel with two letters.
* Mandarin (`zh`) uses accented pinyin or dictionary tone numbers. Use `yue` for written Cantonese and Jyutping. Traditional script alone cannot choose a spoken language.
* Korean (`ko`) suggestions decompose Hangul syllables. Russian (`ru`) uses Cyrillic letter mappings. Arabic (`ar`) and Hebrew (`he`) mappings leave missing vowels unresolved. These are provisional spelling aids. Supply contextual transliterations for connected speech or another script.
* Public Pulse has its own label controls. Counts and evidence keys always use the original. Open a term for its dictionary, source spans, licensed audio where present and saved examples. Unavailable renditions fall back to the original. The saved Lexicon follows the opening Study or Pulse display mode.
* Translation advice defaults to Luna. Sol handles difficult Yoruba, written Cantonese and consequential ambiguity. No provider is called. Record whether English wording is a translation, paraphrase or interpretation.

## Declarative construction

Save UTF-8 JSON and run `python -m vox study board.json` from the registered checkout. The same object works with local POST /api/study. Omit id on creation.

```json
{
  "name": "Port policy",
  "description": "Compare national plans with municipal implementation",
  "template": "Country",
  "typeface": "literary",
  "contrast": true,
  "mode": "combined",
  "places": [
    {"path":"Asia > Japan > 東京","level":"Metropolitan","field":"Subject","status":"Approximate","lat":"35.68","lon":"139.69","note":"City reference point"}
  ],
  "readings": [
    {"original":"東京","lang":"ja","reading":"とうきょう","romaji":"Tōkyō","english":"Tokyo","method":"Editorial place name","certainty":"Review in context"}
  ]
}
```

Template names are Country, Regional, Topic and Local. An existing Study ID copies its layout. On creation a template supplies the widgets. For explicit composition omit template and provide a widgets array instead, e.g. `[{"type":"voices","size":3,"color":"#16394a","density":"expanded"},{"type":"geo","size":2},{"type":"notes","title":"Outstanding evidence","size":1,"body":"Check the launch date."}]`. Available definitions are in `python -m vox workspace`, which contains private data. Pass the complete returned Study including id, revision and widget IDs to update it. A stale revision is rejected.

Annotations use string values. Optional source and statement fields identify local evidence. Location levels are International, Region, National, Administrative, Metropolitan, Municipal and Locality. Fields are Publication, Event, Subject and Community. Status values are Reported, Confirmed, Approximate and Unknown. Readings may also carry candidates, wording, statement and note. Attach homographs to specific passages. Display options are original, reading, romaji, english and combined.

See [design and verification](ATLAS-REPORT.md).