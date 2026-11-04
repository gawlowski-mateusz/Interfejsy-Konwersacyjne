"""Google Cloud Speech-to-Text V2, modele Chirp, rozpoznawanie synchroniczne.

Uwierzytelnienie: zmienna GOOGLE_APPLICATION_CREDENTIALS albo
`gcloud auth application-default login`. Dostępność modelu, regionu i adaptacji
mowy dla pl-PL należy sprawdzić w dokumentacji przed testami.
"""

from __future__ import annotations

from pathlib import Path

from .base import ASRSystem, Transcription


class GoogleChirpSystem(ASRSystem):
    supports_hints = True  # adaptacja mowy (inline phrase set)

    def load(self) -> None:
        from google.api_core.client_options import ClientOptions
        from google.cloud.speech_v2 import SpeechClient
        from google.cloud.speech_v2.types import cloud_speech

        self.cs = cloud_speech
        location = self.cfg.get("location", "eu")
        endpoint = "speech.googleapis.com" if location == "global" else f"{location}-speech.googleapis.com"
        self.client = SpeechClient(client_options=ClientOptions(api_endpoint=endpoint))
        project = self.cfg.get("project")
        if not project:
            raise SystemExit("Ustaw [systems.google].project w config.toml")
        self.recognizer = f"projects/{project}/locations/{location}/recognizers/_"

    def transcribe(self, audio: Path, hints: list[str] | None = None) -> Transcription:
        cs = self.cs
        config = cs.RecognitionConfig(
            auto_decoding_config=cs.AutoDetectDecodingConfig(),
            language_codes=[self.cfg.get("language", "pl-PL")],
            model=self.cfg.get("model", "chirp_3"),
            features=cs.RecognitionFeatures(enable_automatic_punctuation=True),
        )
        if hints:
            boost = self.cfg.get("boost", 10)
            config.adaptation = cs.SpeechAdaptation(phrase_sets=[
                cs.SpeechAdaptation.AdaptationPhraseSet(inline_phrase_set=cs.PhraseSet(
                    phrases=[cs.PhraseSet.Phrase(value=h, boost=boost) for h in hints]))
            ])
        request = cs.RecognizeRequest(recognizer=self.recognizer, config=config,
                                      content=audio.read_bytes())
        response = self.client.recognize(request=request, timeout=self.cfg.get("timeout_s", 60))
        text = " ".join(r.alternatives[0].transcript.strip()
                        for r in response.results if r.alternatives)
        return Transcription(text)
