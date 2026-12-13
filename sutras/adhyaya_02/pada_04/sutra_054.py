"""2.4.54 चक्षिङः ख्याञ्."""

from dataclasses import replace

from dhatupatha import Dhatu, SvaraReference
from sutras.adhyaya_02.pada_04._dhatu_adesha import DhatuAdesha


class ChakshingahKhyan(DhatuAdesha):
    """Substitute ख्याञ् for चक्षिङ् in an आर्धधातुक context."""

    chapter, quarter, number = 2, 4, 54
    text = "चक्षिङः ख्याञ्"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/2/2.4.54.htm"
    )
    source_index = "02.0007"
    substitute_index = "02.0055"

    def substitute(self) -> Dhatu:
        # The ञित् substitute has its own उपदेश and is उभयपदी.
        return replace(
            super().substitute(),
            aupadeshika="ख्याञ्",
            pada="U",
            svara_reference=SvaraReference(
                self.sutra_id, "ख्याञ्", self.source_url, self.text
            ),
        )
