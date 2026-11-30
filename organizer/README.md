# Organizador de Arquivos em Python

Script em Python que organiza automaticamente os arquivos de uma pasta alvo em subpastas de acordo com a extensão do arquivo, com suporte a execução via linha de comando (`argparse`), proteção contra sobrescrita e modo reversível (`--desfazer`) baseado em histórico em JSON.

## Sobre o projeto

Este projeto foi desenvolvido com apoio do **Cursor** e de IA, seguindo a proposta de automação de tarefas repetitivas da atividade **6.3. Exemplo 3: Automatização – “Organizador de Arquivos”** (*Santander Open Academy* — curso *Cursor com Python: desenvolvimento inteligente com IA*), e ampliado com recursos de segurança e reversão.

## O que o script faz

* **Mapeamento de categorias por extensão:** classifica arquivos com base em `pathlib.Path.suffix.lower()` nas categorias:
  * `Imagens`: `.png`, `.jpg`, `.jpeg`, `.gif`
  * `Documentos`: `.pdf`, `.docx`, `.txt`, `.xlsx`
  * `Videos`: `.mp4`, `.avi`, `.mkv`
  * `Musica`: `.mp3`, `.wav`
  * `Outros`: qualquer extensão não listada acima ou arquivos sem extensão
* **Varredura segura na raiz da pasta alvo:** percorre apenas os itens na raiz do diretório escolhido (`iterdir()` + `is_file()`), ignorando subpastas já existentes, o próprio arquivo `organizar.py` e o arquivo `historico_organizacao.json`.
* **Criação automática de subpastas:** cria a pasta de destino da categoria caso ainda não exista (`mkdir(exist_ok=True)`).
* **Prevenção de sobrescrita (`resolver_caminho_destino`):** se já existir um arquivo com o mesmo nome na pasta de destino, adiciona um sufixo numérico (`nome_1.ext`, `nome_2.ext`...) em vez de substituir o arquivo existente.
* **Registro de histórico em JSON (`historico_organizacao.json`):** salva cada movimentação (`origem`, `destino` e `categoria`) para permitir reverter a operação posteriormente.
* **Modo desfazer (`--desfazer`):** lê o histórico em ordem inversa (`reversed(...)`), devolve os arquivos para o diretório de origem, remove subpastas de categoria que ficarem vazias e limpa o arquivo de histórico ao concluir.

## Requisitos

* **Python 3.10+** (utiliza apenas bibliotecas da biblioteca padrão: `argparse`, `json` e `pathlib`; não exige instalação de pacotes externos).

## Como usar

### 1. Testar primeiro em uma pasta isolada (recomendado)

Antes de executar na pasta real de `Downloads`, teste em uma pasta de exemplo com arquivos fictícios:

```bash
python organizar.py --pasta "C:\caminho\para\pasta_teste"
```

### 2. Desfazer a organização

Para reverter as movimentações registradas na pasta alvo:

```bash
python organizar.py --pasta "C:\caminho\para\pasta_teste" --desfazer
```

### 3. Executar na pasta padrão (`Downloads`)

Sem informar `--pasta`, o script utiliza por padrão `Path.home() / "Downloads"`:

```bash
python organizar.py
```

## Estrutura do projeto

```text
organizer/
├── .gitignore
├── organizar.py
└── README.md
```

*(Durante a execução em uma pasta alvo, o script também cria as subpastas de categoria e o arquivo `historico_organizacao.json` dentro do diretório organizado; o `.gitignore` está configurado para não versionar o histórico local).*