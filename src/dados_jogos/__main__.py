import argparse

from . import LIGAS, load_matches


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="python -m dados_jogos", description="Resumo de ligas do football.json")
    p.add_argument("ligas", nargs="*", default=["br.1", "en.1", "es.1"], help="codigos, ex.: br.1 en.1")
    p.add_argument("--temporada", type=int, nargs="+", default=[2025], help="ano em que a temporada comeca")
    p.add_argument("--offline", action="store_true", help="usar so o cache em disco")
    p.add_argument("--listar", action="store_true", help="mostrar as ligas conhecidas e sair")
    a = p.parse_args(argv)
    if a.listar:
        for codigo, info in LIGAS.items():
            print(f"{codigo:5} {info['nome']} ({info['calendario']})")
        return
    df = load_matches(a.ligas, a.temporada, offline=a.offline, somente_jogados=True)
    df["gols"] = df["gols_mandante"] + df["gols_visitante"]
    resumo = df.groupby(["liga", "temporada"]).agg(jogos=("gols", "size"), gols=("gols", "sum"))
    resumo["gols_por_jogo"] = (resumo["gols"] / resumo["jogos"]).round(2)
    print(resumo.to_string())


if __name__ == "__main__":
    main()
