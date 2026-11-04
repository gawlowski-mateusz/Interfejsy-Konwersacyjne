# Pomiar Whispera i Parakeeta na GPU NVIDIA (Windows, PowerShell).
# Uruchom w folderze Cwiczenie-1:  powershell -ExecutionPolicy Bypass -File .\pomiar-gpu.ps1
# Wynik: results\whisper\gpu.* i results\parakeet\gpu.* — te 4 pliki skopiuj z powrotem.
# Przerwany przebieg można wznowić tym samym poleceniem (gotowe nagrania są pomijane).

$ErrorActionPreference = "Stop"
$py = ".\.venv\Scripts\python.exe"

if (-not (Test-Path $py)) {
    Write-Host "== Tworzenie środowiska .venv (wymagany Python 3.11 lub 3.12)"
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { exit 1 }
    & $py -m pip install --upgrade pip
    # onnxruntime-gpu[cuda,cudnn] instaluje też biblioteki CUDA 12 i cuDNN 9 (pakiety nvidia-*),
    # z których korzysta CTranslate2 (Whisper) — osobna instalacja CUDA Toolkit nie jest potrzebna.
    # Wersja 1.26: od 1.27 onnxruntime-gpu przechodzi na CUDA 13, a CTranslate2 4.x wymaga CUDA 12
    # (bez przypięcia Whisper kończy się błędem „cublas64_12.dll is not found").
    & $py -m pip install -r requirements.txt faster-whisper "onnx-asr[hub]" "onnxruntime-gpu[cuda,cudnn]==1.26.*"
    if ($LASTEXITCODE -ne 0) { exit 1 }
    # faster-whisper wymaga pakietu onnxruntime (CPU), który nadpisuje moduł z onnxruntime-gpu.
    # Zostawiamy tylko wersję GPU (filtr VAD Whispera działa z nią tak samo).
    & $py -m pip uninstall -y onnxruntime
    & $py -m pip install --force-reinstall --no-deps "onnxruntime-gpu==1.26.*"
    if ($LASTEXITCODE -ne 0) { exit 1 }
}

Write-Host "== Kontrola zbioru i środowiska GPU"
& $py -m asr_bench validate | Out-Null
& $py -m asr_bench gpu-check
if ($LASTEXITCODE -ne 0) { Write-Host "Środowisko GPU niegotowe — przerwano."; exit 1 }

# Systemy osobno (nie --system all): przy 4 GB VRAM oba modele naraz mogą się nie zmieścić.
foreach ($system in @("parakeet", "whisper")) {
    Write-Host "== Transkrypcja: $system (profil gpu)"
    & $py -m asr_bench transcribe --system $system --profile gpu
    if ($LASTEXITCODE -ne 0) { Write-Host "Błąd przebiegu $system — przerwano."; exit 1 }
}

Write-Host "== Gotowe. Skopiuj na komputer badawczy:"
Get-ChildItem results\whisper\gpu.*, results\parakeet\gpu.* | ForEach-Object { Write-Host "   $($_.FullName)" }
