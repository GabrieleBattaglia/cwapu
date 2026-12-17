# Prove automatiche di CWapu, il menu principale in ordine d'uso.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, modalita' auto).
# Nate con la 8.2.0, issue 24: le scelte arrivano dalla sorgente delle scelte
# di GBUtils, che riceve le voci nell'ordine in cui menu le mostrerebbe.

import os
import sys

import GBUtils
import pytest

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RADICE)

import cwapu  # noqa: E402


@pytest.fixture
def scelte():
    """Registra una sorgente che sceglie dalla lista data e annota l'ordine
    delle voci ricevute; alla fine la toglie."""
    stato = {"da_fare": [], "ordini": []}

    def sorgente(tipo, voci, p, empty_enter):
        stato["ordini"].append([k for k, _ in voci])
        return stato["da_fare"].pop(0)

    GBUtils.sorgente_delle_scelte(sorgente)
    yield stato
    GBUtils.sorgente_delle_scelte(None)


def test_senza_contatori_l_ordine_e_alfabetico(scelte):
    scelte["da_fare"] = ["r"]
    assert cwapu.scegli_comando({}) == "r"
    assert scelte["ordini"][0] == sorted(cwapu.MNMAIN)


def test_il_comando_usato_sale_in_cima(scelte):
    frequenze = {}
    scelte["da_fare"] = ["r", "r", "k", "t"]
    for _ in range(4):
        cwapu.scegli_comando(frequenze)
    assert scelte["ordini"][-1][:2] == ["r", "k"]
    assert frequenze["r"] > frequenze["k"] > 0


def test_m_e_q_non_contano_e_non_invecchiano(scelte):
    frequenze = {"r": 2.0}
    scelte["da_fare"] = ["m", "q"]
    assert cwapu.scegli_comando(frequenze) == "m"
    assert cwapu.scegli_comando(frequenze) == "q"
    assert frequenze == {"r": 2.0}


def test_i_contatori_sono_quelli_del_chiamante(scelte):
    """menu li aggiorna sul posto: chi li ha passati li salva con le
    impostazioni."""
    dati = {"frequenze_menu": {"principale": {}}}
    frequenze = dati["frequenze_menu"]["principale"]
    scelte["da_fare"] = ["s"]
    cwapu.scegli_comando(frequenze)
    assert dati["frequenze_menu"]["principale"] == {"s": 1.0}


def test_le_impostazioni_hanno_la_sezione():
    assert cwapu.DEFAULT_DATA["frequenze_menu"] == {"principale": {}}


def test_i_contatori_tornano_dal_file(tmp_path, monkeypatch):
    """load_settings tiene solo le sezioni di DEFAULT_DATA: i contatori
    devono passare dal file salvato a quello letto."""
    monkeypatch.setattr(cwapu, "SETTINGS_FILE", str(tmp_path / "cwapu_settings.json"))
    dati = cwapu.load_settings()
    dati["frequenze_menu"]["principale"].update({"r": 3.5, "k": 1.0})
    cwapu.save_settings(dati, annuncia=False)
    assert cwapu.load_settings()["frequenze_menu"]["principale"] == {"r": 3.5, "k": 1.0}
