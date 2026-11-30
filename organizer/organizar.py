import argparse
import json
from pathlib import Path

# 1. Pasta alvo padrão
PASTA_ALVO_PADRAO = Path.home() / "Downloads"
NOME_ARQUIVO_HISTORICO = "historico_organizacao.json"

# 2. Categorias de extensões
CATEGORIAS = {
    "Imagens": [".png", ".jpg", ".jpeg", ".gif"],
    "Documentos": [".pdf", ".docx", ".txt", ".xlsx"],
    "Videos": [".mp4", ".avi", ".mkv"],
    "Musica": [".mp3", ".wav"],
}
CATEGORIA_PADRAO = "Outros"

EXTENSAO_PARA_CATEGORIA = {
    ext.lower(): categoria
    for categoria, extensoes in CATEGORIAS.items()
    for ext in extensoes
}

NOME_PROPRIO_SCRIPT = Path(__file__).name


def caminho_historico(pasta_alvo: Path) -> Path:
    return pasta_alvo / NOME_ARQUIVO_HISTORICO


def carregar_historico(pasta_alvo: Path) -> list[dict[str, str]]:
    arq = caminho_historico(pasta_alvo)
    if not arq.exists():
        return []
    with open(arq, "r", encoding="utf-8") as f:
        dados = json.load(f)
    return dados if isinstance(dados, list) else []


def salvar_historico(pasta_alvo: Path, registros: list[dict[str, str]]) -> None:
    arq = caminho_historico(pasta_alvo)
    with open(arq, "w", encoding="utf-8") as f:
        json.dump(registros, f, indent=4, ensure_ascii=False)


def resolver_caminho_destino(pasta_destino: Path, nome_arquivo: str) -> Path:
    """Evita sobrescrever arquivos existentes adicionando sufixo numérico."""
    destino = pasta_destino / nome_arquivo
    if not destino.exists():
        return destino

    base = Path(nome_arquivo).stem
    ext = Path(nome_arquivo).suffix
    contador = 1
    while True:
        candidato = pasta_destino / f"{base}_{contador}{ext}"
        if not candidato.exists():
            return candidato
        contador += 1


def organizar_pasta(pasta_alvo: Path) -> None:
    if not pasta_alvo.exists() or not pasta_alvo.is_dir():
        print(f"Pasta inválida ou inexistente: {pasta_alvo}")
        return

    arquivos = [
        f
        for f in pasta_alvo.iterdir()
        if f.is_file()
        and f.name != NOME_PROPRIO_SCRIPT
        and f.name != NOME_ARQUIVO_HISTORICO
    ]

    historico = carregar_historico(pasta_alvo)
    novos_registros = []

    for arquivo in arquivos:
        ext = arquivo.suffix.lower()
        categoria = EXTENSAO_PARA_CATEGORIA.get(ext, CATEGORIA_PADRAO)

        alvo_dir = pasta_alvo / categoria
        alvo_dir.mkdir(exist_ok=True)

        destino_final = resolver_caminho_destino(alvo_dir, arquivo.name)
        origem_str = str(arquivo.resolve())
        destino_str = str(destino_final.resolve())

        arquivo.rename(destino_final)
        novos_registros.append({
            "origem": origem_str,
            "destino": destino_str,
            "categoria": categoria,
        })
        print(f"Movido: {arquivo.name} -> {categoria}/{destino_final.name}")

    if novos_registros:
        historico.extend(novos_registros)
        salvar_historico(pasta_alvo, historico)
        print(
            f"\nHistórico atualizado com {len(novos_registros)}"
            f" movimento(s) em {caminho_historico(pasta_alvo)}."
        )
    else:
        print("Nenhum arquivo novo para organizar.")


def desfazer_organizacao(pasta_alvo: Path) -> None:
    if not pasta_alvo.exists() or not pasta_alvo.is_dir():
        print(f"Pasta inválida ou inexistente: {pasta_alvo}")
        return

    historico = carregar_historico(pasta_alvo)
    if not historico:
        print("Nenhum histórico encontrado para desfazer.")
        return

    pastas_tocadas = set()
    restaurados = 0
    restantes = []

    for item in reversed(historico):
        origem = Path(item["origem"])
        destino = Path(item["destino"])
        pastas_tocadas.add(destino.parent)

        if not destino.exists():
            print(f"Aviso: arquivo não encontrado em {destino}, pulando.")
            continue

        origem.parent.mkdir(parents=True, exist_ok=True)
        destino_retorno = resolver_caminho_destino(origem.parent, origem.name)
        destino.rename(destino_retorno)
        restaurados += 1
        print(f"Restaurado: {destino.name} -> {destino_retorno}")

    # Remove pastas de categoria que ficaram vazias
    for pasta in sorted(pastas_tocadas, key=lambda p: len(p.parts), reverse=True):
        if pasta.exists() and pasta.is_dir() and not any(pasta.iterdir()):
            pasta.rmdir()
            print(f"Pasta vazia removida: {pasta.name}")

    # Limpa o histórico após desfazer tudo o que existia
    arq_hist = caminho_historico(pasta_alvo)
    if not restantes and arq_hist.exists():
        arq_hist.unlink()

    print(f"\nOrganização desfeita: {restaurados} arquivo(s) restaurado(s).")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Organiza arquivos por extensão e permite desfazer via JSON."
    )
    parser.add_argument(
        "--pasta",
        type=Path,
        default=PASTA_ALVO_PADRAO,
        help="Caminho da pasta a organizar ou desfazer.",
    )
    parser.add_argument(
        "--desfazer",
        action="store_true",
        help="Desfaz a organização usando historico_organizacao.json.",
    )

    args = parser.parse_args()

    if args.desfazer:
        desfazer_organizacao(args.pasta)
    else:
        organizar_pasta(args.pasta)


if __name__ == "__main__":
    main()