# Dados de jogos de futebol num único DataFrame pandas

Este pacote Python baixa jogos de várias ligas do projeto openfootball e entrega tudo num só DataFrame pandas, com data, liga, temporada, mandante, visitante e gols. A função é `load_matches()`, não precisa de chave de API e guarda o que baixou em cache.

![Dados de jogos de futebol de várias ligas unificados num DataFrame pandas](assets/banner.webp)

Atualizado em 17/12/2026. Os dados não ficam neste repositório: vêm do [openfootball/football.json](https://github.com/openfootball/football.json), que é de domínio público (CC0 1.0).

## Ligas suportadas

O catálogo traz onze ligas do football.json:

| Código | Liga | Pasta da temporada |
|---|---|---|
| `br.1` | Brasileirão Série A | `2025` |
| `br.2` | Brasileirão Série B | `2025` |
| `ar.1` | Liga Profesional Argentina | `2025` |
| `mls` | MLS | `2025` |
| `en.1` | Premier League | `2025-26` |
| `es.1` | LaLiga | `2025-26` |
| `de.1` | Bundesliga | `2025-26` |
| `it.1` | Serie A (Itália) | `2025-26` |
| `fr.1` | Ligue 1 | `2025-26` |
| `pt.1` | Primeira Liga | `2025-26` |
| `nl.1` | Eredivisie | `2025-26` |

Você passa só o ano em que a temporada começa. `2025` vira a pasta `2025` nas ligas de calendário anual e `2025-26` nas europeias. O repositório de origem não tem todas as temporadas de todas as ligas. O Brasileirão, por exemplo, aparece nas pastas de 2025 e 2026, mas não na de 2024. Quando o arquivo não existe, o pacote pula a combinação e avisa no log. Com `estrito=True` ele levanta `FileNotFoundError`.

## Instalação

Precisa de Python 3.9 ou mais novo e pandas 2 ou mais novo (testado com Python 3.14 e pandas 3.1). Clone o repositório e instale:

```bash
git clone https://github.com/nucleusexecutorwinch/dados-de-jogos-de-futebol.git
cd dados-de-jogos-de-futebol
pip install .
```

Para rodar os testes: `pip install ".[test]"` e depois `pytest -q`.

## Uso básico

```python
from dados_jogos import load_matches

df = load_matches(["br.1", "en.1", "es.1"], [2025])
print(df.shape)  # (1140, 9)
print(df.loc[[0, 1]].to_string(index=False))
```

Cada chamada devolve uma linha por partida, ordenada por data. A primeira execução baixa um arquivo JSON por liga e temporada. As seguintes leem do disco.

Um exemplo completo, com gols por jogo e vitórias do mandante, está em `exemplos/gols_por_liga.py`:

```bash
python exemplos/gols_por_liga.py
```

```text
                     jogos  gols  gols_por_jogo  vitorias_mandante  pct_mandante
liga                                                                            
Brasileirão Série A    380   959           2.52                191          50.3
LaLiga                 380  1024           2.69                186          48.9
Premier League         380  1045           2.75                162          42.6
```

Os números vêm dos arquivos atuais do football.json e mudam se o projeto corrigir um placar. Também há uma linha de comando que imprime o resumo por liga:

```bash
python -m dados_jogos br.1 en.1 de.1 --temporada 2025
python -m dados_jogos --listar
```

## Formato das colunas

| Coluna | Tipo | Conteúdo |
|---|---|---|
| `data` | `datetime64[ns]` | Dia da partida |
| `liga_codigo` | texto | Código do football.json, como `br.1` |
| `liga` | texto | Nome da liga |
| `temporada` | texto | `2025` ou `2025-26` |
| `rodada` | texto | Rodada como está na fonte, por exemplo `Matchday 1` |
| `mandante` | texto | Time da casa |
| `visitante` | texto | Time visitante |
| `gols_mandante` | `Int64` | Gols no tempo regulamentar, `<NA>` se a partida ainda não tem placar |
| `gols_visitante` | `Int64` | Idem |

Duas escolhas merecem atenção. Os nomes dos times seguem a fonte (`CR Flamengo`, `Liverpool FC`, `Club Atlético de Madrid`) e não são padronizados entre ligas. E os gols contam o tempo regulamentar (`ft`), sem prorrogação nem pênaltis. O football.json grava o placar de duas formas, como objeto `{"ft": [4, 2]}` ou como lista `[0, 0]`, e o pacote lê as duas.

Partidas sem placar entram no DataFrame com `<NA>`. Na temporada 2025-26 da Ligue 1, por exemplo, são 306 partidas no arquivo e 305 com placar. Use `somente_jogados=True` para descartar essas linhas. O caso extremo é a MLS: o arquivo de 2025 tem 510 partidas e só 164 com placar.

## Cache e modo offline

Os arquivos ficam em `~/.cache/dados-de-jogos-de-futebol`. Dá para trocar a pasta com `cache_dir=` ou com a variável `DADOS_JOGOS_CACHE`.

| Situação | O que acontece |
|---|---|
| Temporada com todos os placares | Fica no cache sem prazo |
| Temporada em andamento | Baixa de novo depois de 6 horas (`validade=` em segundos) |
| `offline=True` | Lê só o cache e nunca abre a rede |

## Testes

Os testes usam três recortes minúsculos de arquivos reais, em `tests/fixtures/`, e uma função de download falsa. Nada acessa a internet.

```bash
pytest -q
```

```text
..........                                                               [100%]
10 passed
```

## Fonte e licença dos dados

Os resultados vêm do [openfootball/football.json](https://github.com/openfootball/football.json), dedicado ao domínio público segundo a licença [CC0 1.0](https://raw.githubusercontent.com/openfootball/football.json/master/LICENSE.md). O código deste repositório é MIT. Os recortes em `tests/fixtures/` são trechos desses arquivos.

Se você só precisa do Brasileirão, o [api-futebol-brasileiro](https://github.com/nucleusexecutorwinch/api-futebol-brasileiro) traz tabela e rodada prontas para as Séries A e B. Para consumir dados em JSON sem instalar nada, veja a [API de futebol grátis com jogos e tabela do Brasileirão em JSON](https://nucleusexecutorwinch.github.io/api-futebol-gratis/api-futebol/?utm_source=github&utm_medium=readme&utm_campaign=nucleusexecutorwinch).

## Perguntas frequentes

### Onde achar dados de jogos de futebol grátis para pandas?

No openfootball/football.json, que publica fixtures e resultados em JSON sem cadastro. Este pacote lê esses arquivos e devolve o DataFrame pronto.

### Como juntar várias ligas num só DataFrame?

Passe os códigos para `load_matches()`, por exemplo `load_matches(["br.1", "en.1"], [2025])`. A coluna `liga_codigo` separa cada campeonato.

### Os dados incluem escanteios, cartões ou chutes?

Não. A fonte traz data, rodada, times e placar, e em alguns arquivos gols por jogador. O pacote usa só o que vale para todas as ligas.

### Posso usar os dados em projeto comercial?

Sim. A licença CC0 do football.json não impõe restrições, e o código deste repositório é MIT.
