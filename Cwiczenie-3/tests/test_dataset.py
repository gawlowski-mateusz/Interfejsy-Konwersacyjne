"""Zbiór teksty-sentyment/: konwencja nazw, wykluczenia, cechy wypowiedzi."""

from sent_bench.dataset import EMOTIONS, SENTIMENTS, has_emoji, text_tags

from conftest import DATASET, REQUIRES_TEXTS


@REQUIRES_TEXTS
def test_dataset_size_and_labels():
    items = DATASET.items
    assert len(items) >= 50  # wymaganie z opisu ćwiczenia
    assert all(u.sentiment in SENTIMENTS and u.emotion in EMOTIONS for u in items)
    assert len({u.id for u in items}) == len(items)
    assert not DATASET.errors


@REQUIRES_TEXTS
def test_typo_fixed_and_duplicate_excluded():
    ids = {u.id for u in DATASET.items}
    assert "273185-positive-joy" in ids                         # plik 273185-postive-joy.txt
    assert "272688-positive-surprise" not in ids                # duplikat spoza schematu
    assert any("postive" in w for w in DATASET.warnings)


@REQUIRES_TEXTS
def test_group_texts_present():
    group = [u for u in DATASET.items if u.tags["grupa"]]
    assert len(group) == 10 and {u.index for u in group} == {"264463", "272652"}


def test_tags():
    t = text_tags("Nie sądziłem, że pójdzie tak szybko 😄", "positive", "joy", 10, 30, False)
    assert t["negacja"] and t["emotikony"] and t["krotkie"] and not t["mieszane"]
    t = text_tags("Słuchawki brzmią świetnie, ale się boję", "negative", "fear", 10, 30, False)
    assert t["mieszane"] and not t["negacja"]
    assert text_tags("Ta, jasne ;p", "neutral", "irony", 10, 30, False)["mieszane"]  # neutral-irony


def test_emoticons():
    assert has_emoji("bilet kupiony xD") and has_emoji("super :D") and has_emoji("brawo 👏")
    assert not has_emoji("Proszę podać godziny otwarcia.")
