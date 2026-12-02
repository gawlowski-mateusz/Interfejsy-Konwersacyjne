"""Odczyt odpowiedzi modeli: poprawny JSON, komentarz wokół obiektu, etykiety po polsku, błędy."""

from sent_bench.prompt import JSON_SCHEMA, SYSTEM_PROMPT, parse_response


def test_valid_json():
    r = parse_response('{"uzasadnienie": "Ironia.", "sentyment": "negative", "emocja": "irony", "pewnosc": 85}')
    assert r == {"sentiment": "negative", "emotion": "irony", "confidence": 85,
                 "rationale": "Ironia.", "valid": True}


def test_json_with_surrounding_text_and_polish_labels():
    r = parse_response('Oto wynik: {"sentyment": "Negatywny", "emocja": "złość", "pewnosc": "120"} koniec')
    assert (r["sentiment"], r["emotion"], r["confidence"], r["valid"]) == ("negative", "anger", 100, True)


def test_invalid_label_and_garbage():
    assert not parse_response('{"sentyment": "mixed", "emocja": "joy"}')["valid"]
    assert not parse_response("nie wiem")["valid"]


def test_prompt_lists_all_labels_and_no_dataset_examples():
    for label in JSON_SCHEMA["properties"]["emocja"]["enum"] + JSON_SCHEMA["properties"]["sentyment"]["enum"]:
        assert label in SYSTEM_PROMPT
    assert "Toyota" not in SYSTEM_PROMPT and "Brawo" not in SYSTEM_PROMPT  # zero-shot
