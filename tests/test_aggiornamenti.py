# Prove automatiche di CWapu, il controllo degli aggiornamenti.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# Nate il 14 novembre 2026, con la 8.1.2. update_checker di GBUtils e'
# sostituita da una finta: le prove non toccano la rete e non scaricano
# niente. I testi si confrontano attraverso la traduzione di CWapu, cosi'
# valgono in ogni lingua.

import os
import sys

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RADICE)

import GBUtils  # noqa: E402

import cwapu  # noqa: E402

NON_RIUSCITO = "Controllo aggiornamenti non riuscito, si prosegue."
ULTIMA = "Hai gia' l'ultima versione disponibile ({ver})!"


def controlla(monkeypatch, capsys, esito):
    monkeypatch.setattr(GBUtils, "update_checker", lambda *_argomenti, **_chiavi: esito)
    cwapu.controlla_aggiornamenti()
    return capsys.readouterr().out


def test_senza_tag_dice_che_il_controllo_non_e_riuscito(monkeypatch, capsys):
    """Fino alla 8.1.1 diceva l'ultima versione anche senza confronto."""
    detto = controlla(monkeypatch, capsys, (False, None, None, None))
    assert cwapu._(NON_RIUSCITO) in detto
    assert cwapu._(ULTIMA).format(ver=cwapu.VERSION) not in detto


def test_con_il_tag_dice_l_ultima_versione(monkeypatch, capsys):
    detto = controlla(monkeypatch, capsys, (False, f"v{cwapu.VERSION}", None, None))
    assert cwapu._(ULTIMA).format(ver=cwapu.VERSION) in detto
    assert cwapu._(NON_RIUSCITO) not in detto
