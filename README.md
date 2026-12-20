# Sanskrit Vyutpatti

A work-in-progress Sanskrit derivation engine with a simple Streamlit interface
for exploring Dhātupāṭha entries and rule traces.

## वान्तादेश restriction (6.1.80)

6.1.80 धातोस्तन्निमित्तस्यैव restricts 6.1.79 for a धातु: final ओ/औ
changes to अव्/आव् before a य्-initial प्रत्यय only when that very affix
caused the vowel grade. Guṇa under 7.3.84 (and 7.3.86) and vṛddhi under
7.2.115 retain the triggering affix occurrence. The derivation records the
substitution under 6.1.80 for roots, as in भू + यत् → भव्य and लू + यत् → लव्य;
an explicitly supplied ण्यत् context reaches लाव्य. This does not add a
ण्यत् selection rule. A supplied root-final ओ/औ without that provenance
is blocked, and the trace explains the restriction. Nominal bases remain
outside this restriction, preserving गो + य → गव्य and नौ + य → नाव्य.

Source: [Kāśikā on 6.1.80](https://sanskritdocuments.org/~sanskrit/learning_tools/ashtadhyayi/vyakhya/6/6.1.80.htm).

## Run the app

With [uv](https://docs.astral.sh/uv/) installed:

```sh
uv sync
uv run streamlit run app.py
```

Select a dhātu by index, form, or meaning. Then choose a प्रत्यय, its main
अर्थ category, and the specific use when more than one is available. Expand
**All 12 artha categories** for the course classification. Leave the affix
empty for dhātu preparation. Choose **Run derivation** to see the derived form,
successive states, rule explanations, and any blocks or unresolved conflicts.

The **Audit** page offers dhātu-preparation, तुमुन्, तव्य, तव्यत्, अनीयर्,
and यत् audits.
Select an audit and choose **Run audit**.

**Filter dhātus** narrows the selector by गण, अन्तर्गण, पद, इडागम, and कर्म.
**Advanced dhātu filters** include sound shape, उपदेश, इत् markers, and source
collections. Choose several values to match any of them within one filter.
Entries must satisfy every active filter. **Exclude selected values in** inverts
the chosen filters. Filtering uses the local Dhātupāṭha snapshot.

Derivation elements appear as cards with coloured saṃjñā tags. Whole-element
designations stay on the card; sound-specific designations appear beside the
affected varṇa. A vertical chain shows each state once, joined by its applied
sūtra and
explanation. Resulting cards mark newly assigned tags and retain hidden
sounds with a strike-through and a lopa label. Rule-backed tags open their
notes in a new tab. The card renderer supports dhātus, pratyayas, and other
groups in the engine state; the app's input remains a single Dhātupāṭha entry.

The engine currently implements sūtras 1.1.46–47, 1.1.65, 1.2.27, 1.3.1–1.3.9,
3.1.1, 3.1.25, 3.1.32, 6.1.64–65, 6.1.73, 6.1.75, 7.1.58, 8.2.1, 8.2.78,
8.3.24, 8.4.40–41, 8.4.53, 8.4.58,
and an इर्-इत् vārttika.
“Settled” means those installed rules have no further changes to make; it does
not mean a complete word has been derived. The separate worked अन्वय example
is not run by this app.

6.1.64 reverses initial-ष्-conditioned णत्व in the taught root. Forward
णत्व under 8.4.1–2 applies within an explicitly marked पद or within a
form built with तुमुन्. For example, रिविँ (01.0679) gains नुम् to give
रिन्व्, and 8.4.2 lets र् trigger णत्व across इ in रिण्वितुम्.

See [data/README.md](data/README.md) for the Dhātupāṭha source and svara
comparison.

## Audit aupadeśika-to-dhātu reduction

Run the catalogue-wide diagnostic with:

```sh
uv run python -m unittest -v tests.test_dhatu_derivation
```

It uses the same resolver as the app with root-preparation rules only
(pratyaya-introducing rules are excluded), then compares each resulting
visible form with its listed `dhatu`.
The full-catalogue test intentionally fails while mismatches remain; its
failure message reports the count and representative entries. Gaṇasūtra
catalogue records are excluded because they are not individual dhātus.

The current mismatches are recorded in
[data/audit-mismatches.json](data/audit-mismatches.json). A test fails when the
record is stale, so refresh it after changing the rules:

```sh
uv run python -m audit
```

## Browse sutras

The **Sutras** tab lists the full Aṣṭādhyāyī catalogue. Search by Devanagari
text or sūtra number, filter by adhyāya and pāda, or show only entries with
explanations. **Read explanation** opens the app's existing rule notes and a
source explanation link. References such as `?sutra=1.3.2` open these notes
directly. The catalogue is bundled locally; browsing does not need a network
connection (external source links do).

## णिच् introduction (3.1.25)

The derivation introduces a separate णिच् pratyaya after a चुरादि root.
Its ण् and च् receive इत् through the installed rules and undergo लोप
in one step, leaving इ. For example, चुरँ reaches चुर् + इ, then
7.3.86 supplies गुण to give चोर् + इ. अयादेश and finite endings are not
yet implemented.
The catalogue's optional णिच् entries take the णिच् branch by default;
`SatyapadibhyahNic(include_optional=False)` omits those optional applications.

Named nominal bases are available through the engine's explicit
`Pratipadika(form, dhatvartha=True)` input. The flag asserts the conventional
verbal sense; an unclassified string or an ordinary nominal input does not
trigger the rule. सत्य receives the सूत्र-specific सत्याप preparation.
लोमन् and वर्मन् are supplied as nominal stems; त्वच is the a-final base
specified by the Kāśikā. The app's selector still accepts Dhātupāṭha entries.

Affix introduction follows the existing pre-tripādī root-preparation phase.
This is an engine scheduling boundary, not a general grammatical precedence
rule. The dhātu-preparation audit continues to compare the prepared root
with the catalogue,
without adding pratyayas.

Source: [Kāśikā and Nyāsa on 3.1.25](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.1.25.htm).

### सनाद्यन्त धातु (3.1.32)

Introduced affixes receive प्रत्यय-संज्ञा through 3.1.1 before their इत्
markers are collected and elided together. Placement follows 3.1.2.
For an attached सनादि affix, 3.1.32 creates a group for the base and affix
and assigns धातु to that whole group. The nested card preserves each
component's own tags and the original root's svara reference. The सनादि
class tag links to 3.1.32; 3.1.5 begins the series, while 3.1.25 introduces णिच्.

The Sutras page also explains 3.1.3–5. Affix accent assignment (3.1.3–4)
and sense-conditioned सन् introduction (3.1.5) are reference entries,
not yet executable operations.

### सार्वधातुक and आर्धधातुक (3.4.113–114)

3.4.113 assigns सार्वधातुक to तिङ् and शित् affixes prescribed from a
धातु. 3.4.114 assigns आर्धधातुक to the remaining affixes in that scope,
including चुरादि णिच्. Both appear as linked violet tags on the affix card,
including inside a derived धातु card. Elided श् markers remain available
for classification.

`Pratyaya.dhatoh` records explicit prescribing context for rules outside
the 3.1.91 धातोः heading; simply following a root is insufficient. Unknown
context is left unclassified. Special lakāra exceptions beginning at
3.4.115 are not implemented by these two rules.

### गुण (7.3.84 and 7.3.86)

7.3.84 changes final इक् to its गुण before an attached सार्वधातुक or
आर्धधातुक affix. 7.3.86 handles short इक् in the उपधा position and इक्
before a recorded पुक् augment. The replacement preserves the original
root reference and updates the nested धातु group as well as its component.
ऋ/ॠ → अर् and ऌ → अल् extend all containing groups with a fresh occurrence.

The eligibility checks respect गित्/कित्/ङित् (1.1.5), including अपित्
सार्वधातुक as ङिद्वत् (1.2.4). Mere adjacency, an unclassified affix, a
long उपधा, or a consonant cluster does not trigger short-upadhā गुण.
पुक् insertion, whole-affix lopa/pratyaya-lakṣaṇa and further root-specific
exceptions remain separate operations.

After तस्य लोपः (1.3.9), the current elements lose their उपदेश label,
even when there are no visible इत् targets. Original forms and इत् facts
remain in the trace. A subsequently introduced affix begins its own उपदेश
phase; completion waits for active marker and source-preparation rules.

### वृद्धि and अपवाद precedence (7.2.115–116)

7.2.115 अचो ञ्णिति applies वृद्धि to a final vowel before an attached
ञित् or णित् affix. Its candidate explicitly blocks competing 7.3.84
गुण on the same vowel; textual order cannot reverse this precedence.
The trace records the blocked application and its explanation.

7.2.116 अत उपधायाः changes an अ उपधा to आ in the same ञित्/णित्
context. It leaves इ/उ उपधा to 7.3.86: पच् + णिच् reaches पाच् + इ,
while चुर् + णिच् still reaches चोर् + इ. These rules also recognise
retained, elided markers and do not require a सार्वधातुक/आर्धधातुक label.
Further substitutions and endings remain separate rules.

### गुण and वृद्धि definitions (1.1.1–3)

1.1.1 वृद्धिरादैच् defines वृद्धि as आ, ऐ, औ; 1.1.2 अदेङ्गुणः defines
गुण as अ, ए, ओ. These are vowel classes, including original vowels,
not independent instructions to transform every vowel.

1.1.3 इको गुणवृद्धी supplies the implicit इक् target of गुण/वृद्धि
operations. The engine shares the इक् substitution mappings through this
rule. Explicit targets such as अच् in 7.2.115 and अ in 7.2.116 retain
their own scope. All three definitions have Sutras-page explanations,
and the relevant definitions appear in the substitution's rule details.

1.1.70 तपरस्तत्कालस्य supplies the duration restriction used by these
vowel classes: अत् excludes आ and pluta अ; the following ऐच्/एङ् in
1.1.1–2 likewise retains its stated duration. Its explanation is available
in the Sutras page and the गुण/वृद्धि rule details. This interprets technical
तपर notation; it neither changes vowel duration nor treats ordinary त्
occurrences as markers.

### तुमुन् purpose infinitive (3.3.10)

Choose **धातु → तुमुन् → भविष्यत्कालनिर्देशकाः**. The specific use is
**Purpose of another action** under 3.3.10 तुमुन्ण्वुलौ क्रियायां क्रियार्थायाम्.
In this use,
another action is undertaken for the future action expressed by the root.
The default derivation remains unchanged. The engine API enables the rule
with `TumunnvulauKriyayamKriyarthayam(purpose_infinitive=True)` in its rule set.

तुमुन् attaches to the prepared धातु; for चुरादि roots it follows the
whole णिच्-ending community after its existing preparation steps. It receives
प्रत्यय, कृत् (3.1.93), and आर्धधातुक, and undergoes final न् इत्-lopa.
1.2.46 assigns प्रातिपदिक to the base plus तुमुन्, with separate cards for
the base and affix inside that group.
1.1.39 assigns अव्यय to the whole कृदन्त because the retained affix तुम् ends
in म्.
The second उ is separately omitted as उच्चारणार्थ, following Nyāsa, leaving
तुम्. कृ produces कर्तुम् with the currently installed rules.

7.2.35 आर्धधातुकस्येड् वलादेः adds इट् to a वल्-initial आर्धधातुक
affix after its इत्-lopa. The visible इ belongs to the affix, placed at its
beginning by 1.1.46. 7.2.10 एकाच उपदेशेऽनुदात्तात् blocks that insertion
after an originally एकाच्, अनुदात्त root. The check excludes इत् vowels and
uses the original accented reference or the source's explicit
अनुदात्तोपदेशः annotation; it does not infer the prohibition from later
गुण or pass it from a component root to its सनाद्यन्त community.

6.1.78 एचोऽयवायावः replaces ए, ओ, ऐ, औ with अय्, अव्, आय्, आव्
respectively before a visible vowel in संहिता. It follows गुण/वृद्धि;
the following vowel and the membership of nested धातु cards are preserved.
भू now reaches भवितुम् (भो + इतुम् → भवितुम्), and चुर् reaches
चोरयितुम् (चोरे + इतुम् → चोरयितुम्). पठितुम्, लेखितुम् and कर्तुम्
remain unchanged. Other roots still stop at intermediate forms: additional
इट् exceptions, optionality and later operations remain unimplemented.
Separate पदान्त and प्रगृह्य exceptions to 6.1.78 are not yet implemented.

6.4.48 अतो लोपः removes final short अ before an आर्धधातुक affix when
that अ was already final at affix introduction. Attachments retain that
earlier ending, so an अ exposed or created later does not qualify. The deleted
occurrence remains in the trace with a लोप tag. Its स्थानिवद्भाव for preceding
गुण/वृद्धि conditions prevents a newly exposed उपधा from being strengthened:
कथ + णिच् → कथि, then कथयितुम् with तुमुन्; likewise गणयितुम्.
This implements the relevant 1.1.57 constraint for these vowel rules, not a
general framework for every स्थानिवत् or असिद्धवत् interaction.
The ण्वुल् alternative and other contexts licensing तुमुन् remain separate.

Sources: [7.2.35](https://ashtadhyayi-lite.github.io/sutra/7.2.35.html),
[7.2.10](https://ashtadhyayi-lite.github.io/sutra/7.2.10.html),
[6.1.78](https://ashtadhyayi-lite.github.io/sutra/6.1.78.html),
[6.4.48](https://ashtadhyayi-lite.github.io/sutra/6.4.48.html).

Source: [Kāśikā and Nyāsa on 3.3.10](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.3.10.htm).

### तव्य, तव्यत् and अनीयर् stems (3.1.95–96)

Choose **तव्य**, **तव्यत्** or **अनीयर्**, then use **कृत्याः** and select **भावे**
(the action itself) or **कर्मणि** (the object) where available. Examples
include कर्तव्य, भवितव्य and चोरयितव्य. 3.1.96 introduces the
selected affix after the prepared dhātu, including any required सनादि affix.
3.1.95 assigns कृत्य-संज्ञा and 1.2.46 assigns प्रातिपदिक-संज्ञा to the combined
form. The app displays the unaccented stem before nominal endings. For तव्यत्,
1.3.3 marks final त् as इत् and 1.3.9 elides it. The trace links to
[6.1.185 तित्स्वरितम्](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.1.185.htm)
for its accent function. For अनीयर्, final र् is इत्. The trace documents
[6.1.217 उपोत्तमं रिति](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.1.217.htm).
The unaccented output includes forms such as करणीय and दानीय. 6.1.101
merges अ or आ with the initial अ of this affix. In चुरादि forms such as
चोरणीय, 6.4.51 removes the retained इ of णिच् before अनीयर्. A following
इट् preserves णिच् in forms such as चोरयितुम्.
[Kāśikā and Nyāsa on 6.4.51](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.4.51.htm)

See [3.1.95](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.1.95.htm),
[3.1.96](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.1.96.htm)
and [3.4.70](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.4.70.htm).

The app supports both vārttikas on 3.1.96.
[Kāśikā and Nyāsa on 3.1.96](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.1.96.htm)

- **वस् निवासे (01.1160) → तव्यत् → कृत्याः → कर्तरि** gives **वास्तव्य**. The
  vārttika treats तव्यत् as णित्, triggering उपधावृद्धि under 7.2.116.
- **केलिमर् → कृत्याः → भावे, कर्मणि, or कर्मकर्तरि** gives stems such as
  **पचेलिम** and **भिदेलिम**. Initial क् and final र् are इत् markers.
  The app follows the Kāśikā in offering कर्मकर्तरि.

For अज् (01.0262), 2.4.56 supplies वी before eligible आर्धधातुक affixes.
This gives **वयनीय**, **वेतुम्**, and **वेतव्य**. Before a वलादि affix, the
Kāśikā also permits retaining अज्, giving **अजितुम्** or **अजितव्य**. The
engine selects the वी branch and the audits accept the listed alternatives.
[Kāśikā on 2.4.56](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/2/2.4.56.htm)

For दीधीङ् and वेवीङ्, 1.1.6 blocks गुण and वृद्धि. Before अनीयर्,
6.4.82 replaces final ई with य्, giving **दीध्यनीय** and **वेव्यनीय**.
Before the इ of इट्, 7.4.53 elides final ई, giving **दीधितुम्** and
**वेवितुम्**.
[Commentary on 1.1.6](https://sanskritvidya.com/panini/1/1/6)

## Audit workspace

Open **Audit** from the sidebar (direct URL: `/audit`). Each audit runs only
when requested, and its results remain available while switching between audits.
Use Status and Gaṇa filters to inspect differences, matches, unresolved cases,
missing references or errors. Download all results as CSV, including the rules
applied to each form. “Matching” requires both a settled derivation and an
accepted reference form; “settled” alone is not a correctness check.

The तुमुन् audit uses 2,229 reference entries from the Vidyut-generated dataset
displayed in [Ashtadhyayi.com's कृदन्त tab](https://ashtadhyayi.com/dhatu/01.0023?tab=krut).
These are independent of our engine. It accepts every listed alternative and
reports roots without a reference separately. The source is bundled locally;
running the audit does not require network access. Further इट् exceptions
and later operations currently account for many mismatches.

The **तव्य stems** audit uses the तव्य column from the same pinned source.
It compares uninflected stems and includes source notes for reviewed entries.
The **तव्यत् stems** audit uses the same unaccented forms and additionally
checks that final त् receives इत्-संज्ञा and undergoes लोप. The **अनीयर् stems**
audit compares unaccented stems against the अनीयर् column of the pinned export.
The [reference data notes](data/README.md#तव्य-audit-reference) document the
differences from the raw export.

To add an audit, register an `AuditDefinition` in `audit_registry.AUDITS` with
its title, explanation, source URL, reference loader, and derivation function.
The page, filters and export automatically use that registration. The app and
audit share the affix rule selections in `derivation_options.py`.
The existing `python -m audit` dhātu snapshot command remains available.

### त्रिपादी consonant changes (8.2.30–31, 8.2.39–40, 8.4.55)

- **8.2.30 चोः कुः** changes च-वर्ग to क-वर्ग at a term boundary before
  झल्, or at an explicitly designated पदान्त: पच् + तुम् → पक्तुम्.
- **8.2.31 हो ढः** changes ह् to ढ् in those environments.
- **8.2.39 झलां जशोऽन्ते** applies जश्त्व at an explicit पद boundary,
  independently of the following sound: वाच् → वाक् → वाग्.
- **8.2.40 झषस्तथोर्धोऽधः** changes त्/थ् to ध् after झष्, excluding
  the lexical धा root. With 8.4.53, लभ् + तुम् → लभ्धुम् → लब्धुम्;
  बुध् likewise reaches बोद्धुम् after गुण.
- **8.4.55 खरि च** replaces झल् with the nearest चर् before खर्:
  भिद् → भेद् + तुम् → भेत्तुम्, and भज् → भग् + तुम् → भक्तुम्.
  श्/ष्/स् and already unaspirated voiceless stops remain unchanged.
  A following खर् is required; optional चर्त्व at a pause (8.4.56) is separate.

A bare root's final sound is not automatically पदान्त. The engine currently
requires a group-level पद designation for that branch; automatic पद-संज्ञा
rules remain separate work. Internal taught clusters such as उज्झ् and पिच्च्
are preserved. Under 8.2.1, blocked earlier proposals do not delay त्रिपादी.
The first state-changing त्रिपादी step closes the सपादसप्ताध्यायी phase.
6.3.112 remains eligible as an आश्रयसिद्ध exception when its required लोप is recorded.
Active त्रिपादी rules run in order. Sound-substitution history lets these
8.2 rules read the forms before later changes, so a palatal created by 8.4.40
cannot feed 8.2.30.

**8.2.36** substitutes ष् for the final sound of the named roots and
for छ्/श् endings before झल् or at पदान्त. It takes precedence over 8.2.30
where both apply and supplies the ष् for ष्टुत्व in forms such as यष्टुम्.

These rules do not include the ह् exceptions of 8.2.32–35,
8.2.66, or the later ढ्-lopa and lengthening rules. Their intermediate
outputs should not be read as complete forms in those contexts. For example,
वह् currently reaches वड्ढुम्, pending the remaining operations for वोढुम्.

Sources: [8.2.30](https://ashtadhyayi-lite.github.io/sutra/8.2.30.html),
[8.2.31](https://ashtadhyayi-lite.github.io/sutra/8.2.31.html),
[8.2.39](https://ashtadhyayi-lite.github.io/sutra/8.2.39.html),
[8.2.40](https://ashtadhyayi-lite.github.io/sutra/8.2.40.html),
[8.4.55](https://ashtadhyayi-lite.github.io/sutra/8.4.55.html).
