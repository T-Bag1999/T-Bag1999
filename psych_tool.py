#!/usr/bin/env python3
"""CLI tool voor psychologische test-scores en rapportage."""

from __future__ import annotations

import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class NormBand:
    min_t: float
    max_t: float
    label: str
    interpretation: str


DEFAULT_NORM_BANDS = [
    NormBand(min_t=0, max_t=39, label="Laag", interpretation="Score is lager dan verwacht ten opzichte van de normgroep."),
    NormBand(min_t=40, max_t=59, label="Gemiddeld", interpretation="Score valt binnen het gemiddelde bereik van de normgroep."),
    NormBand(min_t=60, max_t=69, label="Bovengemiddeld", interpretation="Score is duidelijk hoger dan gemiddeld."),
    NormBand(min_t=70, max_t=200, label="Zeer hoog", interpretation="Score is uitzonderlijk hoog en klinisch relevant om verder te duiden."),
]


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def compute_raw_score(test_def: dict[str, Any], responses: dict[str, int]) -> int:
    score = 0
    for item in test_def["items"]:
        item_id = item["id"]
        value = responses.get(item_id)
        if value is None:
            raise ValueError(f"Ontbrekend antwoord voor item '{item_id}'.")
        if value not in item["allowed"]:
            raise ValueError(f"Antwoord '{value}' voor item '{item_id}' is ongeldig.")

        if item.get("reverse", False):
            value = max(item["allowed"]) - value

        score += value
    return score


def estimate_t_score(raw_score: int, norm: dict[str, Any]) -> float:
    mean = norm["mean"]
    std = norm["std"]
    if std <= 0:
        raise ValueError("Norm standaarddeviatie moet > 0 zijn.")
    return 50 + 10 * ((raw_score - mean) / std)


def classify_t_score(t_score: float) -> NormBand:
    for band in DEFAULT_NORM_BANDS:
        if band.min_t <= t_score <= band.max_t:
            return band
    return DEFAULT_NORM_BANDS[-1]


def to_andi_row(participant: dict[str, Any], test_name: str, raw_score: int, t_score: float) -> str:
    fields = [
        participant.get("id", ""),
        participant.get("name", ""),
        str(participant.get("age", "")),
        str(participant.get("gender", "")),
        test_name,
        str(raw_score),
        f"{t_score:.1f}",
    ]
    return "\t".join(fields)


def write_csv(path: Path, row: str) -> None:
    header = ["id", "name", "age", "gender", "test", "raw_score", "t_score"]
    is_new = not path.exists()
    with path.open("a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(header)
        writer.writerow(row.split("\t"))


def build_report(session: dict[str, Any], raw_score: int, t_score: float, band: NormBand) -> str:
    participant = session["participant"]
    test = session["test_name"]
    return (
        f"Rapport psychologische test\n"
        f"============================\n\n"
        f"Deelnemer: {participant.get('name', 'Onbekend')} (ID: {participant.get('id', '-')})\n"
        f"Leeftijd/Geslacht: {participant.get('age', '-')}/{participant.get('gender', '-')}\n"
        f"Test: {test}\n\n"
        f"Resultaten\n"
        f"----------\n"
        f"Ruwe score: {raw_score}\n"
        f"Geschatte T-score: {t_score:.1f}\n"
        f"Classificatie: {band.label}\n\n"
        f"Interpretatie\n"
        f"------------\n"
        f"{band.interpretation}\n\n"
        f"Aanbeveling\n"
        f"----------\n"
        f"Gebruik deze uitkomst samen met klinische observaties en aanvullende testinformatie. "
        f"Controleer de score in ANDI Norms voor definitieve normvergelijking.\n"
    )


def run(session_file: Path, test_file: Path, out_csv: Path | None, report_file: Path | None) -> dict[str, Any]:
    session = load_json(session_file)
    test_def = load_json(test_file)

    raw_score = compute_raw_score(test_def, session["responses"])
    t_score = estimate_t_score(raw_score, test_def["norms"])
    band = classify_t_score(t_score)

    andi_row = to_andi_row(session["participant"], session["test_name"], raw_score, t_score)

    if out_csv:
        write_csv(out_csv, andi_row)

    report = build_report(session, raw_score, t_score, band)
    if report_file:
        report_file.write_text(report, encoding="utf-8")

    return {
        "raw_score": raw_score,
        "t_score": round(t_score, 1),
        "classification": band.label,
        "andi_row": andi_row,
        "report": report,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Bereken ruwe scores en maak rapporten.")
    parser.add_argument("--session", type=Path, required=True, help="Pad naar sessie JSON.")
    parser.add_argument("--test", type=Path, required=True, help="Pad naar testdefinitie JSON.")
    parser.add_argument("--csv", type=Path, help="Optioneel CSV output bestand.")
    parser.add_argument("--report", type=Path, help="Optioneel rapport output (txt).")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = run(args.session, args.test, args.csv, args.report)
    print(f"Ruwe score: {result['raw_score']}")
    print(f"T-score: {result['t_score']}")
    print(f"Classificatie: {result['classification']}")
    print("\nKopieer voor ANDI Norms:")
    print(result["andi_row"])


if __name__ == "__main__":
    main()
