import matplotlib.pyplot as plt
import pandas as pd

# 1. Carregar dados CSV
df = pd.read_csv("vendas.csv", parse_dates=["data"])
df["receita"] = df["quantidade"] * df["valor"]

print(df.head())

# 2. Calcular o total de vendas por mês
df["mes"] = df["data"].dt.to_period("M").astype(str)
total_vendas_por_mes = df.groupby("mes")["receita"].sum()

print("\nVendas por mês:")
print(total_vendas_por_mes)

# 3. Determinar o produto mais vendido e de maior receita
vendas_por_produto = df.groupby("produto").agg(
    quantidade=("quantidade", "sum"),
    receita=("receita", "sum"),
)

produto_mais_vendido = vendas_por_produto["quantidade"].idxmax()
qtd_mais_vendida = int(vendas_por_produto.loc[produto_mais_vendido, "quantidade"])

produto_maior_receita = vendas_por_produto["receita"].idxmax()
valor_maior_receita = float(
    vendas_por_produto.loc[produto_maior_receita, "receita"]
)

print(
    f"\nProduto mais vendido (unidades): {produto_mais_vendido}"
    f" ({qtd_mais_vendida} un.)"
)
print(
    f"Produto de maior receita: {produto_maior_receita}"
    f" ({valor_maior_receita:.2f})"
)

# 4. Gráfico de vendas por mês
nome_grafico_mes = "vendas_por_mes.png"
plt.figure(figsize=(10, 6))
plt.bar(total_vendas_por_mes.index, total_vendas_por_mes.values)
plt.title("Vendas por Mês")
plt.xlabel("Mês")
plt.ylabel("Total de Vendas")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(nome_grafico_mes)
plt.show()

# 5. Gráfico dos 5 principais produtos por receita
nome_grafico_top5 = "top5_produtos.png"
top5_receita = vendas_por_produto.nlargest(5, "receita")

plt.figure(figsize=(10, 6))
plt.bar(top5_receita.index, top5_receita["receita"])
plt.title("Os 5 Principais Produtos por Receita")
plt.xlabel("Produto")
plt.ylabel("Receita")
plt.tight_layout()
plt.savefig(nome_grafico_top5)
plt.show()

# 6. Gerar relatório em report.txt
melhor_mes = total_vendas_por_mes.idxmax()
pior_mes = total_vendas_por_mes.idxmin()

resumo_mes = df.groupby("mes").agg(
    registros=("produto", "count"),
    unidades=("quantidade", "sum"),
    receita=("receita", "sum"),
)

linhas_report = [
    "=" * 60,
    "RELATÓRIO DE VENDAS MENSAIS - 2025",
    "=" * 60,
    f"Total de registros analisados : {len(df)}",
    f"Total de unidades vendidas     : {int(df['quantidade'].sum())}",
    f"Receita total (qtd * valor)    : {df['receita'].sum():.2f}",
    f"Receita média por registro     : {df['receita'].mean():.2f}",
    f"Mês de maior receita           : {melhor_mes} ({total_vendas_por_mes.loc[melhor_mes]:.2f})",
    f"Mês de menor receita           : {pior_mes} ({total_vendas_por_mes.loc[pior_mes]:.2f})",
    f"Mais vendido (unidades)        : Produto {produto_mais_vendido} ({qtd_mais_vendida} un.)",
    f"Maior receita total            : Produto {produto_maior_receita} ({valor_maior_receita:.2f})",
    "",
    "-" * 60,
    "VENDAS POR MÊS",
    "-" * 60,
]

for mes, row in resumo_mes.iterrows():
    linhas_report.append(
        f"{mes} | Registros: {int(row['registros']):2d} | Unidades: {int(row['unidades']):3d} | Receita: {row['receita']:8.2f}"
    )

linhas_report.extend([
    "",
    "-" * 60,
    "RANKING DE PRODUTOS POR RECEITA (TOP 5)",
    "-" * 60,
])

for rank, (prod, row) in enumerate(top5_receita.iterrows(), start=1):
    linhas_report.append(
        f"{rank}º Produto {prod} | Receita: {row['receita']:8.2f} | Unidades: {int(row['quantidade']):3d}"
    )

linhas_report.extend([
    "",
    "-" * 60,
    "ARQUIVOS DE GRÁFICOS GERADOS",
    "-" * 60,
    f"- {nome_grafico_mes}",
    f"- {nome_grafico_top5}",
    "=" * 60,
])

with open("report.txt", "w", encoding="utf-8") as arquivo:
    arquivo.write("\n".join(linhas_report))

print("\nRelatório salvo em report.txt")

html_report = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <title>Relatório de Vendas Mensais - 2025</title>
  <style>
    body {{ font-family: Arial, sans-serif; max-width: 900px; margin: 32px auto; padding: 0 16px; color: #222; }}
    .cards {{ display: flex; gap: 16px; flex-wrap: wrap; margin-bottom: 24px; }}
    .card {{ background: #f4f6f9; padding: 14px 18px; border-radius: 8px; flex: 1; min-width: 180px; }}
    img {{ max-width: 100%; height: auto; margin-top: 12px; border: 1px solid #e5e7eb; border-radius: 6px; }}
  </style>
</head>
<body>
  <h1>Relatório de Vendas Mensais - 2025</h1>
  <div class="cards">
    <div class="card"><strong>Receita Total</strong><br>{df['receita'].sum():.2f}</div>
    <div class="card"><strong>Unidades Vendidas</strong><br>{int(df['quantidade'].sum())}</div>
    <div class="card"><strong>Mais Vendido (Qtd)</strong><br>Produto {produto_mais_vendido} ({qtd_mais_vendida} un.)</div>
    <div class="card"><strong>Maior Receita</strong><br>Produto {produto_maior_receita} ({valor_maior_receita:.2f})</div>
  </div>
  <h2>Vendas por Mês</h2>
  <img src="{nome_grafico_mes}" alt="Gráfico de Vendas por Mês">
  <h2>Top 5 Produtos por Receita</h2>
  <img src="{nome_grafico_top5}" alt="Gráfico Top 5 Produtos por Receita">
</body>
</html>
"""

with open("report.html", "w", encoding="utf-8") as f_html:
    f_html.write(html_report)