"""Rules that keep the devotional section correct and respectful.

archive.org subject tags are loose: "translation of holy books" uploads tagged
"bible, dharma, quran" put Quran recordings into the Buddhist and Christian
lists, and "kirtan" put Krishna songs under Sikh. So an item is placed by what
its own title says first, and by its tags only if the title says nothing.
Anything that points to two religions, or to none, is skipped.

The app has the same rules in lib/app/services/devotional_rules.dart. Change both.
"""
import re

_WORDS = {
    "hindu": r"hindu\w*|bhajan\w*|bhagava[dt]h?\s*gita|bhagvad|gita|geeta|hanuman|krishn?a|krsna|ramayan\w*|ramcharit\w*|mahabharat\w*|"
             r"aarti\w*|aarati|chalisa|shiva?|mahadev|ganesh\w*|ganapat\w*|durga|devi|lakshmi|laxmi|saraswat\w*|vishnu|narayan\w*|"
             r"upanishad\w*|vedic|vedas?|veda\w*|yajur\w*|rigveda|purana\w*|bhagavatam?|bhagwat|stotr\w*|strotr\w*|suprabhat\w*|"
             r"sahasranam\w*|iskcon|satyanarayan\w*|radhe?|gayatri|sundar\s?kand|vedanta|shambhu|shankar\w*|shivay|namah|puja|pooja|satsang|swami|भजन\w*|आरती|चालीसा|गीता|रामायण|हनुमान|कृष्ण|शिव",
    "islam": r"islam\w*|muslim\w*|qur.?an\w*|koran|coran|al-?quran|allah|sura[ht]?|surah|tafs[ie]r\w*|hadith|hadis|naat\w*|nasheed\w*|anasheed|"
             r"adh?an|azan|murott?al\w*|murattal|tilaw\w*|hatim|meali|tamil meal|anachid|suda[iy]s|afas[iy]|ghamd[iy]|shur[ae]\w?[iy]m|minshawi|hussary|basset|basit|ramadh?an|muhammad|sheikh|syeikh|khutbah?|dua|zikr|dhikr|namaz|"
             r"\S*(?:قرآن|القران|قران|مصحف|تلاو|الشيخ|للقارئ|أنشود|أناشيد|اناشيد|نشيد|تكبيرات|أذكار|اذكار|الاذان|الأذان|أدعية|رقية|سورة|اسلام|إسلام)\S*",
    "christian": r"christ\w*|bible|biblia|biblica|gospel|jesus|j[ée]sus|psalms?|psalmi|salmos?|genesis|exodus|testament\w*|evang\w*|catholic|church|"
                 r"rosary|novena|chaplet|hymns?|apostle\w*|epistle\w*|[ée]p[iî]tres?|puritan\w*|spurgeon|worship|praise songs?|holy spirit|saint|st\.",
    "sikh": r"sikh\w*|gurbani|gurmat|granth|shabads?|shabd|waheguru|japji|japuji|sukhmani|rehras|ardaas|guru nanak|nanak|gobind singh|"
            r"kirtan sohila|gurdwara|harmandir|asa di (?:vaa?r|war)|salok mahalla|salok sehaskriti|bhai \w+ singh|ਗੁਰ\w*|ਸ਼ਬਦ|ਕੀਰਤਨ",
    "buddhist": r"buddh\w*|dhamma\w*|zen|tibetan|vipassana|theravada|mahayana|sutta\w*|sutras?|dalai lama|lama|bhikkhu|ajahn|thich|"
                r"metta|pali canon|avalokiteshwara|om mani padme\w*|พระ\S*|ธรรม\S*",
}
_RX = {k: re.compile(r"(?<!\w)(?:%s)(?!\w)" % v, re.I) for k, v in _WORDS.items()}

# People and groups linked to violent extremism, plus adult content. Google Play
# policy and plain decency both rule these out of a devotional list.
_BLOCK = re.compile(
    # Names, not ordinary religious words: "jihad", "qaida" (a children's Quran
    # primer) and common surnames must not be blocked on their own.
    r"jash?im\s?udd?in.{0,12}rahmani|awlaki|aulaqi|العولقي|abdullah.azzam|عبد الله عزام|mujahideen|"
    r"\bisis\b|\bisil\b|داعش|al.?qaeda|تنظيم القاعدة|taliban|طالبان|bin.?laden|بن لادن|zawahiri|الظواهري|"
    r"العصف المأكول|كتائب القسام|عز الدين القسام|سرايا القدس|al.?qassam|bhindranwale|\bspeeches of\b|hezbollah|\bhamas\b|ajnad.media|kama.?sutra|erotic|sexual|tantra sex", re.I)
_JUNK = re.compile(r"ring\s?tones?|\bwww\.|https?:|\.com\b|\.net\b|\btest\b|untitled|new recording|\bepisode \d+\b.*\bradio\b|^episode \d+|^[a-z]+\d+$", re.I)


# Taken out by hand on 24 Dec 2026: stories, novels and radio plays with loose
# tags, titles that are only a number, and one item from an extremist preacher.
_REMOVED_IDS = {
    "dasgrunegesicht_1309_librivox", "mystic_will_1207_librivox", "8thanniversary_1308_librivox",
    "6thanniversary_1108_librivox", "OTRR_Ranger_Bill_Singles", "contesethistoirespreferesdesenfants_001_1003_librivox",
    "the_ole_in_the_ark_2307.poem_librivox", "an_unwilling_guest_1901_librivox", "cuentosescogidos_1510_librivox",
    "kama_sutra_1008_librivox", "mufti_jashim_uddin_rahmani", "Ocean_in_a_Drop", "ringtone_201307",
    "002_20191029", "036_20230220_202302",
    "cdpray012",
    "Episode33-TheHawkAndTheDove",
    "WhStory",
    "SpeechesOfBabaJarnailSinghBhindranwale",
    "SpeechesOfBabaJarnailSinghBhindranwale-Part2",
}


def is_allowed(title: str, creator: str = "", subjects="", identifier: str = "") -> bool:
    if identifier in _REMOVED_IDS:
        return False
    text = " ".join([title, creator, subjects if isinstance(subjects, str) else " ".join(map(str, subjects or [])), identifier])
    if _BLOCK.search(text):
        return False
    if _JUNK.search(title):
        return False
    return sum(ch.isalpha() for ch in title) >= 4  # "036" tells a listener nothing


# When only the tags speak for an item, these show it is something else.
_NOT_DEVOTIONAL = re.compile(
    r"fiction|novel|romance|short stor|old.?time radio|\botr\b|fairy|adventure|western|mystery|poetry|librivox anniversary|"
    r"politic|literature|adultery|news|debate|comedy|podcast", re.I)


def religions_in(text: str) -> set:
    text = text.replace("_", " ").replace("-", " ")
    found = {k for k, rx in _RX.items() if rx.search(text)}
    if not found and re.search(r"\bdharma\b", text, re.I):
        return {"hindu", "buddhist"}  # used by both: unclear on its own
    if "dharma" in text.lower() and found - {"hindu", "buddhist"}:
        found.add("buddhist")
    return found


def classify(title: str, creator: str = "", subjects="") -> str | None:
    """The one religion this item clearly belongs to, or None if unsure."""
    subj = subjects if isinstance(subjects, str) else " ; ".join(map(str, subjects or []))
    for text in (title, creator, subj):
        if text is subj and _NOT_DEVOTIONAL.search(f"{title} {subj}"):
            return None
        found = religions_in(text or "")
        if len(found) == 1:
            return found.pop()
        if len(found) > 1:
            return None
    return None
