"""Extract यत् stems from the Vidyut data used by Ashtadhyayi.com."""

from .import_tumun_reference import import_reference

if __name__ == "__main__":
    import_reference(
        "yat", "यत्", source_page="https://ashtadhyayi.com/dhatu/01.0001?tab=krut"
    )
