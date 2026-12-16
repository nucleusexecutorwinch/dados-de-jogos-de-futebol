import urllib.error
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def baixar_falso():
    """Troca a rede por arquivos de tests/fixtures. Conta as chamadas."""
    chamadas = []

    def baixar(url):
        chamadas.append(url)
        pasta, arquivo = url.rsplit("/", 2)[-2:]
        caminho = FIXTURES / f"{pasta}_{arquivo}"
        if not caminho.exists():
            raise urllib.error.HTTPError(url, 404, "Not Found", None, None)
        return caminho.read_bytes()

    baixar.chamadas = chamadas
    return baixar
