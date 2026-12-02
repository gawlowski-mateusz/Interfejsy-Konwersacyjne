"""Wiersz poleceń: python -m sent_bench <polecenie> [opcje]

  validate   sprawdza zbiór (nazwy, etykiety, duplikaty) i podaje statystyki
  classify   klasyfikuje wszystkie wypowiedzi wybranym narzędziem (wyniki/<system>/)
  evaluate   liczy miary (accuracy, precision, recall, F1, macierze pomyłek), raport i LaTeX
  pdf        kompiluje sprawozdanie (sprawozdanie/sprawozdanie.tex) do PDF
"""

from __future__ import annotations

import argparse
import json
import sys

from .config import load_config


def cmd_validate(cfg, args) -> int:
    from .dataset import dataset_stats, load_dataset

    ds = load_dataset(cfg)
    for w in ds.warnings:
        print(f"UWAGA  {w}")
    for e in ds.errors:
        print(f"BŁĄD   {e}")
    print(json.dumps(dataset_stats(ds), ensure_ascii=False, indent=2))
    return 1 if ds.errors else 0


def cmd_classify(cfg, args) -> int:
    from .classify import run_classification

    for name in (cfg.systems if args.system == "all" else [args.system]):
        print(run_classification(cfg, name, ids=args.ids, force=args.force, limit=args.limit))
    return 0


def cmd_evaluate(cfg, args) -> int:
    from .evaluate import evaluate_all, write_outputs

    result = evaluate_all(cfg)
    for k, p in write_outputs(result, cfg).items():
        print(f"{k}: {p}")
    return cmd_pdf(cfg, args) if args.pdf else 0


def cmd_pdf(cfg, args) -> int:
    import shutil
    import subprocess

    tex_dir = cfg.base / "sprawozdanie"
    if not (cfg.out_dir / "latex" / "makra.tex").exists():
        print("Brak wyniki/latex — najpierw uruchom `evaluate`.")
        return 1
    if not shutil.which("lualatex"):
        print("Brak lualatex w PATH — zainstaluj dystrybucję LaTeX (np. MiKTeX).")
        return 1
    cmd = ["lualatex", "-interaction=nonstopmode", "-halt-on-error", "-output-directory=build",
           "sprawozdanie.tex"]
    (tex_dir / "build").mkdir(exist_ok=True)
    for _ in range(2):  # spis treści, odwołania
        done = subprocess.run(cmd, cwd=tex_dir, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
        if done.returncode:
            print(done.stdout[-3000:])
            print(f"Kompilacja nieudana (kod {done.returncode}) — szczegóły w sprawozdanie/build/")
            return done.returncode
    shutil.copy(tex_dir / "build" / "sprawozdanie.pdf", tex_dir / "sprawozdanie.pdf")
    print(f"pdf: {tex_dir / 'sprawozdanie.pdf'}")
    named = cfg.section("output").get("pdf_name")
    if named:
        shutil.copy(tex_dir / "sprawozdanie.pdf", tex_dir / named)
        print(f"pdf: {tex_dir / named}")
    return 0


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="sent_bench", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", help="ścieżka do config.toml")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    p = sub.add_parser("classify")
    p.add_argument("--system", required=True, help="nazwa z [systems] albo „all”")
    p.add_argument("--ids", nargs="+", help="tylko wskazane wypowiedzi")
    p.add_argument("--limit", type=int, help="najwyżej N wypowiedzi (test)")
    p.add_argument("--force", action="store_true", help="usuń poprzednie wyniki")
    p = sub.add_parser("evaluate")
    p.add_argument("--pdf", action="store_true", help="po ewaluacji skompiluj sprawozdanie do PDF")
    sub.add_parser("pdf")

    args = parser.parse_args(argv)
    cfg = load_config(args.config)
    handler = {"validate": cmd_validate, "classify": cmd_classify, "evaluate": cmd_evaluate,
               "pdf": cmd_pdf}[args.cmd]
    return handler(cfg, args)


if __name__ == "__main__":
    raise SystemExit(main())
