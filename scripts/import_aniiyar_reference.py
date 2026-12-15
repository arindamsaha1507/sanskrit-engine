"""Extract अनीयर् stems from the Vidyut data used by Ashtadhyayi.com."""

from .import_tumun_reference import import_reference

if __name__ == "__main__":
    import_reference("aniiyar", "अनीयर्", use_overrides=False)
