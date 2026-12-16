"""Baixa temporadas do football.json e monta um unico DataFrame."""
from __future__ import annotations

import json
import logging
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Iterable

import pandas as pd

from .ligas import LIGAS, pasta_da_temporada

BASE_URL = "https://raw.githubusercontent.com/openfootball/football.json/master"
COLUNAS = [
    "data", "liga_codigo", "liga", "temporada", "rodada",
    "mandante", "visitante", "gols_mandante", "gols_visitante",
]
log = logging.getLogger(__name__)


def _pasta_cache(cache_dir=None) -> Path:
    padrao = os.environ.get("DADOS_JOGOS_CACHE") or Path.home() / ".cache" / "dados-de-jogos-de-futebol"
    pasta = Path(cache_dir or padrao)
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta


def _baixar(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "dados-de-jogos-de-futebol/0.1"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def _placar(score):
    """Gols no tempo regulamentar (ft). Aceita {'ft': [a, b]}, [a, b] ou ausente."""
    if isinstance(score, dict):
        score = score.get("ft")
    if isinstance(score, (list, tuple)) and len(score) == 2:
        return score[0], score[1]
    return None, None


def _json_da_temporada(codigo, pasta, cache, validade, offline, baixar):
    """JSON de uma liga/temporada, do cache ou da rede. None se nao existe."""
    arquivo = cache / f"{pasta.replace('/', '_')}_{codigo}.json"
    if arquivo.exists():
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        completa = all(_placar(m.get("score"))[0] is not None for m in dados.get("matches", []))
        fresco = time.time() - arquivo.stat().st_mtime < validade
        # temporada com todos os placares nao muda mais: fica no cache sem prazo
        if offline or completa or fresco:
            return dados
    if offline:
        return None
    url = f"{BASE_URL}/{pasta}/{codigo}.json"
    try:
        bruto = baixar(url)
    except urllib.error.HTTPError as erro:
        if erro.code == 404:
            return None
        raise
    arquivo.write_bytes(bruto)
    return json.loads(bruto.decode("utf-8"))


def _linhas(dados, codigo, pasta):
    nome = LIGAS[codigo]["nome"]
    for jogo in dados.get("matches", []):
        gm, gv = _placar(jogo.get("score"))
        yield {
            "data": jogo.get("date"),
            "liga_codigo": codigo,
            "liga": nome,
            "temporada": pasta,
            "rodada": jogo.get("round"),
            "mandante": jogo.get("team1"),
            "visitante": jogo.get("team2"),
            "gols_mandante": gm,
            "gols_visitante": gv,
        }


def load_matches(
    ligas: Iterable[str] = ("br.1", "en.1", "es.1"),
    temporadas: Iterable[int] = (2025,),
    *,
    cache_dir=None,
    validade: int = 6 * 3600,
    offline: bool = False,
    somente_jogados: bool = False,
    estrito: bool = False,
    baixar=_baixar,
) -> pd.DataFrame:
    """Carrega jogos de varias ligas num unico DataFrame.

    ligas: codigos do football.json (veja ``dados_jogos.LIGAS``).
    temporadas: ano em que a temporada comeca. 2025 vira a pasta "2025" para
        ligas de calendario anual (Brasil) e "2025-26" para as europeias.
    offline: usa so o cache em disco.
    somente_jogados: descarta partidas sem placar.
    estrito: levanta FileNotFoundError se uma liga/temporada nao existir;
        por padrao ela e pulada com um aviso.
    """
    cache = _pasta_cache(cache_dir)
    tabelas = []
    for codigo in ligas:
        for ano in temporadas:
            pasta = pasta_da_temporada(codigo, int(ano))
            dados = _json_da_temporada(codigo, pasta, cache, validade, offline, baixar)
            if dados is None:
                if estrito:
                    raise FileNotFoundError(f"{codigo} {pasta} nao existe no football.json (ou nao esta no cache)")
                log.warning("pulando %s %s: arquivo nao encontrado", codigo, pasta)
                continue
            tabelas.append(pd.DataFrame(_linhas(dados, codigo, pasta), columns=COLUNAS))
    if not tabelas:
        return pd.DataFrame(columns=COLUNAS).astype(_tipos())
    df = pd.concat(tabelas, ignore_index=True)
    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df = df.astype(_tipos())
    if somente_jogados:
        df = df.dropna(subset=["gols_mandante", "gols_visitante"])
    return df.sort_values(["data", "liga_codigo", "mandante"], kind="stable").reset_index(drop=True)


def _tipos():
    return {
        "data": "datetime64[ns]",
        "gols_mandante": "Int64",
        "gols_visitante": "Int64",
    }
