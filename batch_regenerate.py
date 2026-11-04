#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
Universal Batch Kurdish Purification & Gemini TTS Audio Regenerator
=============================================================================
Iterates through all case dossiers in data/:
  1. Radically purifies Kurdish texts (removing foreign loanwords, protecting
     Peshmerga red line for non-Kurdish cases, standardizing Kurdistan regions).
  2. Updates JSON & JS datasets atomically.
  3. Synthesizes full-length Central Kurdish audio stories using Google Gemini
     TTS deep male voice 'Algenib' in Single Input / Single Turn mode.
  4. Saves directly to data/audio/{case_id}.wav.
  5. Pauses 3 seconds between cases to avoid API rate limits.
  6. Displays clean progress: [X/N] Regenerated clean Kurdish text and audio for: {title}...
=============================================================================
"""

import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from agent import (
    batch_regenerate_all_cases,
    setup_logging,
    acquire_lock,
    release_lock,
)


def run_batch():
    setup_logging(verbose=False)
    if not acquire_lock():
        sys.exit(1)

    try:
        force = "--force" in sys.argv
        count = batch_regenerate_all_cases(
            sleep_between_cases=3.0,
            force=force,
            fresh_threshold_hours=6.0,
        )
        print(f"\n✨ All done! Successfully updated and verified {count} case dossier(s).")
        return 0
    except Exception as e:
        print(f"\n❌ Error during batch regeneration: {e}")
        return 1
    finally:
        release_lock()


if __name__ == "__main__":
    sys.exit(run_batch())

