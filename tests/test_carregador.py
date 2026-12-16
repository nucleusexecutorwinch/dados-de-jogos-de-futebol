import pandas as pd
import pytest

from dados_jogos import COLUNAS, LIGAS, load_matches, pasta_da_temporada


def carregar(tmp_path, baixar, **kw):
    return load_matches(["br.1", "en.1", "es.1"], [2025], cache_dir=tmp_path, baixar=baixar, **kw)


def test_pasta_da_temporada():
    assert pasta_da_temporada("br.1", 2025) == "2025"
    assert pasta_da_temporada("en.1", 2025) == "2025-26"
    assert pasta_da_temporada("en.1", 1999) == "1999-00"
    with pytest.raises(KeyError):
        pasta_da_temporada("xx.9", 2025)


def test_colunas_e_tipos(tmp_path, baixar_falso):
    df = carregar(tmp_path, baixar_falso)
    assert list(df.columns) == COLUNAS
    assert str(df["data"].dtype) == "datetime64[ns]"
    assert str(df["gols_mandante"].dtype) == "Int64"


def test_junta_as_tres_ligas(tmp_path, baixar_falso):
    df = carregar(tmp_path, baixar_falso)
    assert len(df) == 4 + 4 + 4
    assert df.groupby("liga_codigo").size().to_dict() == {"br.1": 4, "en.1": 4, "es.1": 4}
    assert set(df["temporada"]) == {"2025", "2025-26"}
    assert set(df["liga"]) == {LIGAS[c]["nome"] for c in ("br.1", "en.1", "es.1")}


def test_placar_nos_dois_formatos(tmp_path, baixar_falso):
    df = carregar(tmp_path, baixar_falso)
    liverpool = df[df["mandante"] == "Liverpool FC"].iloc[0]
    assert (liverpool["gols_mandante"], liverpool["gols_visitante"]) == (4, 2)  # {"ft": [4, 2]}
    sp = df[df["mandante"] == "São Paulo FC"].iloc[0]
    assert (sp["gols_mandante"], sp["gols_visitante"]) == (0, 0)  # formato antigo [0, 0]


def test_jogo_sem_placar_vira_na(tmp_path, baixar_falso):
    df = carregar(tmp_path, baixar_falso)
    futuro = df[df["mandante"] == "Time A"].iloc[0]
    assert futuro["gols_mandante"] is pd.NA
    assert len(carregar(tmp_path, baixar_falso, somente_jogados=True)) == 11


def test_ordenado_por_data(tmp_path, baixar_falso):
    df = carregar(tmp_path, baixar_falso)
    assert df["data"].is_monotonic_increasing


def test_cache_evita_segunda_chamada(tmp_path, baixar_falso):
    carregar(tmp_path, baixar_falso)
    assert len(baixar_falso.chamadas) == 3
    # es.1 tem jogo sem placar: vence a validade e baixa de novo; as outras duas ficam no cache
    carregar(tmp_path, baixar_falso, validade=0)
    assert len(baixar_falso.chamadas) == 4


def test_offline_usa_so_o_cache(tmp_path, baixar_falso):
    carregar(tmp_path, baixar_falso)
    n = len(baixar_falso.chamadas)
    df = carregar(tmp_path, baixar_falso, offline=True)
    assert len(df) == 12 and len(baixar_falso.chamadas) == n


def test_offline_sem_cache_pula(tmp_path, baixar_falso):
    assert carregar(tmp_path, baixar_falso, offline=True).empty


def test_liga_inexistente_e_pulada_ou_erro(tmp_path, baixar_falso):
    df = load_matches(["br.1"], [2024], cache_dir=tmp_path, baixar=baixar_falso)
    assert df.empty and list(df.columns) == COLUNAS
    with pytest.raises(FileNotFoundError):
        load_matches(["br.1"], [2024], cache_dir=tmp_path, baixar=baixar_falso, estrito=True)
