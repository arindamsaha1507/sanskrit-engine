# Interface assets

`NotoSerifDevanagari.woff2` is the variable Noto Serif Devanagari font,
converted from the [Google Fonts source TTF](https://github.com/google/fonts/blob/main/ofl/notoserifdevanagari/NotoSerifDevanagari%5Bwdth,wght%5D.ttf)
using FontTools' WOFF2 encoder, without subsetting or changing glyphs.
The SIL Open Font License is included in `OFL-NotoSerifDevanagari.txt`.
The app embeds the font locally so Devanagari does not depend on a visitor's
installed fonts or a third-party font service.

`app.css` styles the study workspace and element cards. Native Streamlit
controls use the matching palette in `.streamlit/config.toml`.
