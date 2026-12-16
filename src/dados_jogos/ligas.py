"""Catalogo das ligas do openfootball/football.json que o pacote conhece."""

# calendario "europeu": pasta "2025-26" (temporada que cruza o ano)
# calendario "anual": pasta "2025" (temporada dentro do mesmo ano)
LIGAS = {
    "br.1": {"nome": "Brasileirão Série A", "pais": "Brasil", "calendario": "anual"},
    "br.2": {"nome": "Brasileirão Série B", "pais": "Brasil", "calendario": "anual"},
    "ar.1": {"nome": "Liga Profesional Argentina", "pais": "Argentina", "calendario": "anual"},
    "mls": {"nome": "MLS", "pais": "EUA e Canadá", "calendario": "anual"},
    "en.1": {"nome": "Premier League", "pais": "Inglaterra", "calendario": "europeu"},
    "es.1": {"nome": "LaLiga", "pais": "Espanha", "calendario": "europeu"},
    "de.1": {"nome": "Bundesliga", "pais": "Alemanha", "calendario": "europeu"},
    "it.1": {"nome": "Serie A (Itália)", "pais": "Itália", "calendario": "europeu"},
    "fr.1": {"nome": "Ligue 1", "pais": "França", "calendario": "europeu"},
    "pt.1": {"nome": "Primeira Liga", "pais": "Portugal", "calendario": "europeu"},
    "nl.1": {"nome": "Eredivisie", "pais": "Holanda", "calendario": "europeu"},
}


def pasta_da_temporada(codigo: str, ano_inicial: int) -> str:
    """Devolve o nome da pasta no football.json: '2025' ou '2025-26'."""
    if codigo not in LIGAS:
        raise KeyError(f"liga desconhecida: {codigo!r}. Disponiveis: {', '.join(LIGAS)}")
    if LIGAS[codigo]["calendario"] == "anual":
        return str(ano_inicial)
    return f"{ano_inicial}-{(ano_inicial + 1) % 100:02d}"
