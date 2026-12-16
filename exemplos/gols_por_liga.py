"""Gols por jogo e vitórias do mandante em três ligas, temporada 2025 (2025-26 na Europa)."""
from dados_jogos import load_matches

df = load_matches(["br.1", "en.1", "es.1"], [2025], somente_jogados=True)
df["gols"] = df["gols_mandante"] + df["gols_visitante"]
df["mandante_venceu"] = df["gols_mandante"] > df["gols_visitante"]

resumo = df.groupby("liga").agg(
    jogos=("gols", "size"),
    gols=("gols", "sum"),
    gols_por_jogo=("gols", "mean"),
    vitorias_mandante=("mandante_venceu", "sum"),
)
resumo["pct_mandante"] = (100 * resumo["vitorias_mandante"] / resumo["jogos"]).round(1)
resumo["gols_por_jogo"] = resumo["gols_por_jogo"].round(2)
print(resumo.to_string())
