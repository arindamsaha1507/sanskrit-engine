# Dhātupāṭha source

Ashtadhyayi.com publishes this Dhātupāṭha in its
[data repository](https://github.com/ashtadhyayi-com/data).
The snapshot in `dhatupatha.json` comes from
[dhatu/data.txt at revision 1ad4bfd](https://github.com/ashtadhyayi-com/data/blob/1ad4bfdf66bf73763e4be689d37382e46288bfe4/dhatu/data.txt).
The project hooks normalize its JSON formatting and line endings.

The following user-confirmed corrections are applied to the snapshot:

| Index   | Field      | Source     | Corrected |
| ------- | ---------- | ---------- | --------- |
| 01.0167 | aupadeshik | कक्ख       | कक्खँ     |
| 01.0208 | aupadeshik | पेबृ       | पेबृँ     |
| 01.0648 | dhatu      | क्षीव्     | क्षिव्    |
| 01.0648 | aupadeshik | क्षीवुँ    | क्षिवुँ   |
| 01.1048 | dhatu      | सूर्क्ष्य् | सूक्ष्य्  |
| 01.1048 | aupadeshik | षूर्क्ष्यँ | षूक्ष्यँ  |
| 05.0038 | dhatu      | ऋक्ष्      | ऋक्षि     |
| 10.0180 | dhatu      | गूद्       | गूर्द्    |
| 10.0397 | dhatu      | रंह्       | रङ्ग्     |
| 10.0397 | aupadeshik | रन्ह्      | रङ्गँ     |
| 10.0470 | dhatu      | कर्ण       | कर्ण्     |

For 03.0021 कितँ ज्ञाने, the local snapshot uses सेट् and उदात्तोपदेशः,
following the [accented Dhātupāṭha index](https://sanskritdocuments.org/doc_z_misc_major_works/dhatupatha_index_svara.pdf#page=11)
and Vidyut's `kita~` reading. This gives केतितुम् in the तुमुन् audit.

For 04.0121 पुषँ विभागे, the local snapshot uses सेट् and उदात्तोपदेशः.
The [Dhātupāṭha index](https://sanskritdocuments.org/doc_z_misc_major_works/Dhatupatha-dhatu-Index-CorrAug14.pdf#page=46)
lists this entry as सेट्, and Vidyut reads `puza~`. This agrees with
पोषितुम् in the [published कृदन्त tab](https://ashtadhyayi.com/dhatu/04.0121?tab=krut).

For 04.0127 ञिष्विदाँ गात्रप्रक्षरणे, the local snapshot uses सेट् and
उदात्तोपदेशः, following Vidyut's `YizvidA~` and स्वेदितुम् in the
[published कृदन्त tab](https://ashtadhyayi.com/dhatu/04.0127?tab=krut).
The [Kāśikā on 7.2.10](https://avg-sanskrit.org/sutras/7-2-10.html) also
distinguishes उदात्त ञिष्विदा from the अनिट् reading that yields स्वेत्ता.

For 05.0038 ऋक्षि हिंसायाम्, the local snapshot retains final इ and lists the
root as सेट्, following the [published कृदन्त forms](https://ashtadhyayi.com/dhatu/05.0038?tab=krut),
including ऋक्षियित and ऋक्षयितुम्. The upstream catalogue marks it अनिट्
and describes इ as उच्चारणार्थ. With इ retained, the root has two vowels,
so 7.2.10 does not block इट्. The अनुदात्त accent on ऋ is retained.

For 02.0007 चक्षिङ्, the इ is explicitly identified as उच्चारणार्थ, based on
the user's explanation. This annotation is kept separately from the source
snapshot; pronunciation-only sounds are not inferred from spelling.

For **10.0368 षदँ पद्यर्थे**, the derivation starts with the required उपसर्ग
**आङ्**, following the reading आङः षद पद्यर्थे. With णिच् the तुमुन् audit
derives **आसादयितुम्**. The requirement is specific to this चुरादि entry.
[Dhātupāṭha index](https://sanskritdocuments.org/doc_z_misc_major_works/dhatupathaindex.pdf#page=5)

For **10.0397 रङ्गँ गतौ**, the local snapshot follows the accented
Dhātupāṭha and Vidyullekha. The earlier local reading **रन्हँ** was based on
the Ashtadhyayi.com source spelling **रन्ह्**. The _Kṣīrataraṅgiṇī_ reads
**रहि गतौ** in the corresponding position. With **रङ्गँ**, the तुमुन् audit
derives **रङ्गयितुम्**. [Accented Dhātupāṭha](https://sanskritdocuments.org/doc_z_misc_major_works/dhatupatha_svara.html)
· [Vidyullekha](https://ambuda-org.github.io/vidyullekha/?tab=dhatu&dhatu=10.0397)
· [Kṣīrataraṅgiṇī, p. 324](https://jainqq.org/pagetext/Kshir_Tarangini/002433/381)

## Irregular dhātu citations

These source forms are retained; their underlying aupadeśika forms are unclear:

- 01.0925 छदिः: the source describes इः as a धातु-निर्देश involving इक्,
  with इ indicating मित्त्व.
- 01.1166 ऋति: a सौत्र धातु, described as त्-final but cited with इ.

The audit excludes the explicitly identified citation or pronunciation
material when deriving the root. This is not a general implementation of इक्,
मित्त्व, or a method for inferring the underlying aupadeśika form.

## Svara comparison

`dhatu-svara-comparison.json` pairs all 2,259 catalogue IDs with
[Vidyut's MIT-licensed Dhātupāṭha](https://github.com/ambuda-org/vidyut/blob/615d463d7ac39de9a739c3b726b5c557dee6d0e6/vidyut-prakriya/data/dhatupatha.tsv)
from the Ambuda project. Vidyut starts from Ashtadhyayi.com and draws its
svaras partly from SanskritVerb and partly from mechanical inference.
See [Vidyut's data notes](https://docs.rs/crate/vidyut-prakriya/0.1.0/source/data/README.md).
The comparison preserves the original Ashtadhyayi.com spellings, before the
corrections above.

The comparison transliterates Vidyut's SLP1 to Devanagari and compares
NFC-normalized forms. The second pass ignores only svara marks; it retains
nasalization, vowel length, and consonants. There are 1,480 exact matches,
770 accent-only differences, and nine other form differences.

[Sanskrit Documents](https://sanskritdocuments.org/doc_z_misc_major_works/dhatupatha_index_svara.html)
was consulted by hand for selected entries:

- 01.0268 and 01.1165 have a third prefix spelling, ट्वोँ.
- For 01.0648, the app follows the short-इ reading क्षिवुँ in the
  [accented Dhātupāṭha](https://sanskritdocuments.org/doc_z_misc_major_works/dhatupatha_svara.html)
  and Vidyut. The Sanskrit Documents index also records the variant क्षीवुँ,
  which is the reading in the Ashtadhyayi.com snapshot.
- 02.0007 and 10.0397 support the Vidyut form.
- 07.0011 retains ञिऽइन्धीँ with its own accent placement.
- 10.0037 supports अट्टँ, with an avagraha in the index.
- 01.0208 points to a different headword at that number in Sanskrit Documents.
  Its cross-edition alignment needs review.
- For 01.1048, the app follows Vidyut's षूक्ष्यँ, as used in the
  [published कृदन्त forms](https://ashtadhyayi.com/dhatu/01.1048?tab=krut).
  The Ashtadhyayi.com headword षूर्क्ष्यँ is preserved in the source
  comparison. The accented Dhātupāṭha lists the रेफ reading under 1.586.

## Aṣṭādhyāyī catalogue

`sutras.json` contains all 3,983 records from Ashtadhyayi.com's
[sutraani/data.txt at revision 1ad4bfd](https://github.com/ashtadhyayi-com/data/blob/1ad4bfdf66bf73763e4be689d37382e46288bfe4/sutraani/data.txt).
It retains the source's sūtra text unchanged, mapping `a`, `p`, `n`, and `s`
to `chapter`, `quarter`, `number`, and `text`, and sorting numerically by reference.
The app loads this snapshot offline. Explanation availability is determined
from the local `SUTRAS` registry; catalogue inclusion does not imply that a
rule is implemented. App notes use existing supporting-rule descriptions or
rule-class documentation, with links to their source explanations.

Teaching citations refer to verified slides from Neelesh Bodas's
[_Kṛdantaprakaraṇam_ lecture series](https://drive.google.com/drive/folders/1NigbG7PE0Sk7Ywo1te-ymeJ6aliQoebF).
`TEACHING_SLIDES` in `sutra_catalogue.py` records lecture and slide numbers
alongside the specific point each slide supports. For 6.4.77, lecture 21,
slide 9 explains इयङ् and उवङ्, and lecture 12, slide 8 explains the general
अपवाद principle. The direct attribution of यणादेशापवाद comes from the
[Nyāsa on 6.4.77](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.4.77.htm).

Dhātu cards show an original-form reference throughout the derivation. They
prefer a manually checked `svara_reference`, then preserve any svaras already
present in the input. For unaccented inputs, the bundled Vidyut form is used
only when removing its svara marks yields the same spelling as the current
input (including nasalization). Otherwise the input form is retained. Each
reference names and links its source. These are display references only;
they do not change the derivation input, and missing svaras are not invented.

## तुमुन् audit reference

`tumun-reference.json` contains the तुमुन् forms displayed in
[Ashtadhyayi.com's कृदन्त tab](https://ashtadhyayi.com/dhatu/01.0023?tab=krut).
The page loads Vidyut-generated forms from
[`dhatuforms_vidyut_shuddha_krut.txt`](https://github.com/ashtadhyayi-com/data/blob/1ad4bfdf66bf73763e4be689d37382e46288bfe4/dhatu/dhatuforms_vidyut_shuddha_krut.txt),
at the same pinned commit as the Dhātupāṭha input. The upstream export has
2,229 Dhātupāṭha base indices with तुमुन् forms. Semicolons separate upstream
alternatives. Each alternative's first comma-delimited field gives its तुमुन् form.
The remaining fields hold gendered forms and are unused for this अव्यय.
The importer retains all alternatives, including slash-separated variants,
and removes duplicates. For example, 01.0023 supplies गूर्दितुम्.
This replaces the older `dhatuforms_krut.txt` baseline to match the website.
Missing entries remain missing and are never generated by our engine.
The JSON records the source URL, commit, page and generation provenance.
Reproduce the extraction with
`python scripts/import_tumun_reference.py` (network required only to import).
The reference is a comparison baseline, not a claim that every listed form or
sense is beyond review.

### Documented local corrections

`tumun-reference-overrides.json` records reviewed corrections separately from
upstream data. The importer checks the original forms before applying each
correction and embeds the notes in `tumun-reference.json`; re-importing therefore
preserves them. A changed upstream value requires review rather than a silent
replacement. Audit results and CSV exports include a Reference note column.
An empty list of replacement forms removes a reference that the site suppresses.

The shared कृदन्त importer requires a reviewed entry for **01.0114 ष्वक्कँ**,
**02.0007 चक्षिङ्**, and **06.0174 फुल्** whenever the upstream column supplies
forms for them. When adding a प्रत्यय, record its raw `upstream_forms`, the
accepted `forms`, a `note`, and a `source_url` in its
`<name>-reference-overrides.json`. The accepted forms may agree with the
export if the review confirms them. If a review is missing or the upstream
forms change, the import stops before writing the snapshot. These reviews
check the effects of सत्व-प्रतिषेध, the substitutions for चक्षिङ्, and
कुटादि membership in the context of the particular प्रत्यय.

For **01.0114 ष्वक्कँ**, the local reference is **ष्वक्कितुम्**, replacing
Vidyut's **स्वक्कितुम्**. The सत्व-प्रतिषेध vārttika associated with 6.1.64
retains initial ष्; the Nyāsa explicitly discusses ष्वक्क् and gives ष्वक्कते.
See [the commentary on 6.1.64](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.1.64.htm).
The derivation trace exposes this prohibition as `varttika.satva-pratishedha`
blocking 6.1.64 rather than silently filtering out the root.

For **01.0922 श्रा पाके**, the website shows a घटादि cross-reference to
01.1067 श्रै and 02.0048 श्रा and suppresses the independent forms. The audit
therefore omits the raw export's **श्रितुम्** for 01.0922 and displays the
source note. [Ashtadhyayi.com entry](https://ashtadhyayi.com/dhatu/01.0922?tab=krut)

For **01.0923 ज्ञा मारणतोषणनिशामनेषु**, the website shows a घटादि
cross-reference to 09.0043 ज्ञा and 10.0118 ज्ञप् for the specified senses.
The audit omits the raw export's **ज्ञितुम्** for 01.0923 and displays the
source note. [Ashtadhyayi.com entry](https://ashtadhyayi.com/dhatu/01.0923)

For **06.0174 फुलँ सञ्चलने**, the audit expects **फुलितुम्**. The
_Kṛdantarūpamālā_ treats फुल् as a कुटादि variant of स्फुल् and follows
the forms of कुट्. 1.2.1 makes तुमुन् ङिद्वत् and 1.1.5 blocks guṇa.
Vidyut's numeric कुटादि range excludes 06.0174, giving the upstream
**फोलितुम्**. [Kṛdantarūpamālā entry](https://kosha.sanskrit.today/word/sa/%E0%A4%AB%E0%A5%81%E0%A4%B2)
· [Vidyut's कुटादि lookup](https://github.com/ambuda-org/vidyut/blob/main/vidyut-prakriya/src/dhatupatha.rs#L237-L247)

## तव्य audit reference

`tavya-reference.json` uses the same pinned Vidyut export as the तुमुन् audit.
The first comma-delimited field of each semicolon-separated तव्य alternative
contains the प्रातिपदिक. The following fields give gendered inflections.
Regenerate the bundled snapshot with
`python -m scripts.import_tavya_reference`.

The raw export supplies 2,229 stems by base index. The audit records five
reviewed differences in `tavya-reference-overrides.json`. It uses ष्वक्कितव्य
and फुलितव्य for the same reasons as the corresponding तुमुन् forms above.
For चक्षिङ्, it accepts ख्यातव्य and क्शातव्य, corresponding to the prefixed
examples in the [Kāśikā on 2.4.54](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/2/2.4.54.htm).
The site treats 01.0922 and 01.0923 as cross-references, so their audit rows
retain the derivation and show the source note with no reference stem.

The pinned export supplies a तव्य column with unaccented stems. The तव्यत्
audit uses those spellings for the shared भावे / कर्मणि forms. It also checks
that 1.3.3 marks the final त् of तव्यत् and 1.3.9 removes it. Verification of
accent placement requires accented तव्यत् reference forms.

## अनीयर् audit reference

`aniiyar-reference.json` extracts the 2,229 अनीयर् stem entries from the
same pinned Vidyut export. Regenerate it with
`python -m scripts.import_aniiyar_reference`.

For **01.0114 ष्वक्कँ**, `aniiyar-reference-overrides.json` records the
upstream **स्वक्कनीय** and sets the expected stem to **ष्वक्कणीय**. The
सत्व-प्रतिषेध vārttika retains initial ष्, as in the तुमुन् and तव्य audits.
In this stem, the retained ष् triggers णत्व under 8.4.2.
[Nyāsa on 6.1.64](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.1.64.htm)

For **02.0007 चक्षिङ्**, the override retains the upstream **चक्षणीय** and
sets the expected stem to **ख्यानीय**. Aṣṭādhyāyī Sahajabodha derives
ख्यानीयम् via the ख्याञ् substitution of 2.4.54 before अनीयर्.
[Aṣṭādhyāyī Sahajabodha on अनीयर्](https://vishvasa.github.io/sanskrit/vyAkaraNam/pANinIyam/dhAtu-prakriyA/articles/dIxita-puShpA/3_kRdanta-prakaraNa/024_anIyar_pratyaya/)

For **06.0174 फुलँ सञ्चलने**, the override records the upstream **फोलनीय** and
sets the expected stem to **फुलनीय**. As in the तुमुन् and तव्य audits, फुल्
is treated as a कुटादि variant of स्फुल्. Under 1.2.1, अनीयर् is ङिद्वत्, so
1.1.5 blocks the guṇa prescribed by 7.3.86.
[Kṛdantarūpamālā entry](https://kosha.sanskrit.today/word/sa/%E0%A4%AB%E0%A5%81%E0%A4%B2)
