---
name: Sanskrit Vyutpatti
description: A quiet study workspace for Sanskrit derivations.
colors:
  primary: "#365e51"
  background: "#f7f5ef"
  secondary-surface: "#eeece4"
  paper: "#fffef9"
  ink: "#272c29"
  muted: "#62675f"
  line: "#d6d8ce"
  root-background: "#deede3"
  root-text: "#24513a"
  affix-background: "#e6e6f6"
  affix-text: "#4c4380"
  marker-background: "#f9e7cd"
  marker-text: "#794816"
  source-background: "#e9ece5"
  source-text: "#4a5543"
  other-background: "#dcebf2"
  other-text: "#28536b"
typography:
  body:
    fontFamily: '"Source Sans", "Noto Serif Devanagari", sans-serif'
  form:
    fontFamily: '"Noto Serif Devanagari", "Nirmala UI", serif'
    fontSize: "2.4rem"
    lineHeight: 1.7
  tag:
    fontSize: "0.85rem"
    fontWeight: 550
    lineHeight: 1.65
  context:
    fontSize: "0.78rem"
    lineHeight: 1.6
rounded:
  card: "14px"
  tag: "999px"
spacing:
  element-gap: "0.8rem"
  tag-gap: "0.4rem"
  card-padding: "1.15rem 1.25rem"
components:
  element-card:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
    padding: "{spacing.card-padding}"
  root-tag:
    backgroundColor: "{colors.root-background}"
    textColor: "{colors.root-text}"
    rounded: "{rounded.tag}"
    typography: "{typography.tag}"
  affix-tag:
    backgroundColor: "{colors.affix-background}"
    textColor: "{colors.affix-text}"
    rounded: "{rounded.tag}"
    typography: "{typography.tag}"
  marker-tag:
    backgroundColor: "{colors.marker-background}"
    textColor: "{colors.marker-text}"
    rounded: "{rounded.tag}"
    typography: "{typography.tag}"
  source-tag:
    backgroundColor: "{colors.source-background}"
    textColor: "{colors.source-text}"
    rounded: "{rounded.tag}"
    typography: "{typography.tag}"
  other-tag:
    backgroundColor: "{colors.other-background}"
    textColor: "{colors.other-text}"
    rounded: "{rounded.tag}"
    typography: "{typography.tag}"
---

# Design System: Sanskrit Vyutpatti

## Overview

**Creative North Star: "Quiet study workspace"**
Warm paper surfaces and dark ink support close reading of Sanskrit. The
forms and their assigned saṃjñās carry the visual emphasis; the controls
remain familiar Streamlit controls.

**Key Characteristics:**

- Prominent Devanagari forms.
- Coloured tags with explicit designation names.
- Clear separation between element-level and sound-level information.

## Colors

The green primary accent accompanies a warm neutral workspace. Green tags
identify धातु, violet tags identify प्रत्यय and affix subclasses, ochre tags
identify इत्, and sage tags identify source designations. Other designations
use the blue pair.

**The Explicit Label Rule.** Colour supports the written saṃjñā; it never
replaces it. A tag appears only when the state records that designation.

## Typography

Source Sans is Streamlit's interface face. The bundled Noto Serif Devanagari
provides Sanskrit coverage and the larger element forms; its license and
provenance are in `assets/README.md`. Mobile forms reduce to 2rem. Native
Streamlit heading and body sizes remain in use.

## Layout

The main container has a maximum width of 1160px. Element cards wrap with
an initial flex basis of 210px and stretch within available space. Below
600px they take full width and use 1rem padding. Derivation states form a
single vertical chain on desktop and mobile. Each
state appears once, with an indented sūtra connector leading to the next
state. Connectors use a fine green line and a downward arrowhead. Captions
have a maximum measure of 75ch.

## Elevation & Depth

Element cards use a single fine border and a lighter paper surface. They
have no shadow. Horizontal rules separate trace steps and sound annotations.

## Shapes

Cards use gently rounded corners; designation tags use pill shapes. Native
inputs, buttons, tabs, and expanders retain Streamlit's interaction geometry.

## Components

### Element cards

Show the visible form prominently. Dhātu cards always retain a sourced
original-form reference with available svara marks; other elements show
original-form context when it changes. Whole-element tags appear above the
sound annotations. Marker
subgroups remain inside their parent card instead of becoming extra elements.

**The Bearer Rule.** A designation stays beside the element or sound that
bears it. Do not promote a sound's इत् tag to the whole dhātu.

### Derived dhātu cards

A धातु group formed by 3.1.32 encloses its base and affix cards. Its own
धातु tag applies to the whole combination; child tags remain on their
bearers. Children use the warm workspace surface and wrap vertically on
mobile. They are not repeated as top-level cards. सनादि uses the violet
affix-tag palette.

### Designation tags

Newly assigned facts receive an explicit NEW label in the after-state.
Numeric rule references link to the app's sutra notes in a new tab; input
and other nonnumeric designations remain plain tags. Links underline on
hover and have a green focus outline with an offset.

### Lopa and trace states

Hidden sounds remain as struck-through annotations with an explicit lopa
label. A completely hidden element displays ∅ and retains its designations.
Sūtra connectors, rule targets, explanations, blocked applications,
and unresolved decisions remain visible in the derivation workflow.

### Native controls

The Streamlit theme supplies the warm background, secondary surface, ink,
and green primary colour. Forms use a paper surface and fine border. Sidebar
navigation separates the Derive & Sutras workspace from the Audit
page. The workspace retains Derive and Sutras tabs. Audit uses a registry-backed
selector, an explicit Run audit button, summary counts, Status/Gaṇa filters,
and CSV export. Audits run independently and preserve their own results.

## Do's and Don'ts

- Do render assigned saṃjñās from the derivation state.
- Do retain hidden sounds as explanatory evidence.
- Do preserve readable Sanskrit when system fonts are unavailable.
- Present dropdowns in the order धातु → अर्थ → प्रत्यय. Currently अर्थ
  offers भविष्यति with तुमुन् for the purpose infinitive under 3.3.10 and
  भावे / कर्मणि with तव्य or तव्यत् for a कृत्य stem under 3.1.95–96. An empty
  प्रत्यय selection keeps dhātu-only preparation.
- Don't infer new grammatical designations from an element's appearance.
