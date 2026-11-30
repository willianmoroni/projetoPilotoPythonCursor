import json
import os
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

ARQUIVO_TAREFAS = "tarefas.json"
tarefas = []
proximo_id = 1


def carregar_dado():
    global tarefas, proximo_id
    if os.path.exists(ARQUIVO_TAREFAS):
        with open(ARQUIVO_TAREFAS, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
            if isinstance(dados, list):
                tarefas = dados
                if tarefas:
                    maior_id = max(tarefa.get("id", 0) for tarefa in tarefas)
                    proximo_id = maior_id + 1
                else:
                    proximo_id = 1


def salvar_dado():
    with open(ARQUIVO_TAREFAS, "w", encoding="utf-8") as arquivo:
        json.dump(tarefas, arquivo, indent=4, ensure_ascii=False)


def adicionar_tarefa(texto):
    global proximo_id
    tarefas.append({"id": proximo_id, "texto": texto, "feito": False})
    proximo_id += 1
    salvar_dado()


def completar_tarefa(id):
    for tarefa in tarefas:
        if tarefa["id"] == id:
            tarefa["feito"] = True
            salvar_dado()
            break


def excluir_tarefa(id):
    global tarefas
    tarefas = [tarefa for tarefa in tarefas if tarefa["id"] != id]
    salvar_dado()


carregar_dado()


@app.route("/")
def index():
    tarefas_ordenadas = sorted(tarefas, key=lambda t: t["feito"])
    return render_template("index.html", tarefas=tarefas_ordenadas)


@app.route("/adicionar", methods=["POST"])
def adicionar():
    texto_tarefa = request.form.get("texto_tarefa")
    if texto_tarefa:
        adicionar_tarefa(texto_tarefa)
    return redirect("/")


@app.route("/completar/<int:id>")
def completar(id):
    completar_tarefa(id)
    return redirect("/")


@app.route("/excluir/<int:id>")
def excluir(id):
    excluir_tarefa(id)
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)