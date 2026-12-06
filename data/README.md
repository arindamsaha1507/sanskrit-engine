# Dhātupāṭha source

Ashtadhyayi.com publishes this Dhātupāṭha in its
[data repository](https://github.com/ashtadhyayi-com/data).
The snapshot in `dhatupatha.json` comes from
[dhatu/data.txt at revision 1ad4bfd](https://github.com/ashtadhyayi-com/data/blob/1ad4bfdf66bf73763e4be689d37382e46288bfe4/dhatu/data.txt).
The project hooks normalize its JSON formatting and line endings.

## Svara comparison

`dhatu-svara-comparison.json` pairs all 2,259 catalogue IDs with
[Vidyut's MIT-licensed Dhātupāṭha](https://github.com/ambuda-org/vidyut/blob/615d463d7ac39de9a739c3b726b5c557dee6d0e6/vidyut-prakriya/data/dhatupatha.tsv)
from the Ambuda project. Vidyut starts from Ashtadhyayi.com and draws its
svaras partly from SanskritVerb and partly from mechanical inference.
See [Vidyut's data notes](https://docs.rs/crate/vidyut-prakriya/0.1.0/source/data/README.md).

The comparison transliterates Vidyut's SLP1 to Devanagari and compares
NFC-normalized forms. The second pass ignores only svara marks; it retains
nasalization, vowel length, and consonants. There are 1,480 exact matches,
770 accent-only differences, and nine other form differences.

[Sanskrit Documents](https://sanskritdocuments.org/doc_z_misc_major_works/dhatupatha_index_svara.html)
was consulted by hand for selected entries:

- 01.0268 and 01.1165 have a third prefix spelling, ट्वोँ.
- 01.0648 lists both क्षिवुँ and क्षीवुँ.
- 02.0007 and 10.0397 support the Vidyut form.
- 07.0011 retains ञिऽइन्धीँ with its own accent placement.
- 10.0037 supports अट्टँ, with an avagraha in the index.
- 01.0208 and 01.1048 point to different headwords at those numbers in
  Sanskrit Documents. Their cross-edition alignment needs review.
