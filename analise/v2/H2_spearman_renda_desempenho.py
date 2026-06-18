"""
H2 — Spearman: Renda familiar (Q007) × desempenho geral no ENEM 2024
Nível de análise: UF (n=27) — restrição LGPD impede join individual.

NOTA_GERAL = média(NU_NOTA_CN, NU_NOTA_CH, NU_NOTA_LC, NU_NOTA_MT, NU_NOTA_REDACAO)
calculada por linha em RESULTADOS, depois agregada como mediana por UF.
Renda: mediana de Q007 ordinal por UF (1=A … 17=Q), de PARTICIPANTES.

H0: não há associação monotônica entre renda e desempenho geral (ρ = 0).
H1: há associação positiva significativa (ρ > 0, p < 0,05).
"""
import sys
import os
import pandas as pd
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ─── Caminhos ────────────────────────────────────────────────────────────────
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RESULTADOS_CSV   = os.path.join(ROOT, "DADOS", "RESULTADOS_2024.csv")
PARTICIPANTES_CSV = os.path.join(ROOT, "DADOS", "PARTICIPANTES_2024.csv")
DIR_CSV = os.path.join(ROOT, "analise", "v2", "resultados")
DIR_PNG = os.path.join(ROOT, "analise", "v2", "graficos")
os.makedirs(DIR_CSV, exist_ok=True)
os.makedirs(DIR_PNG, exist_ok=True)

CHUNKSIZE = 50_000
LEITURA_KWARGS = dict(sep=";", encoding="latin-1", low_memory=False)

# Mapeamento Q007 (letra → ordinal 1–17)
MAP_RENDA = {c: i + 1 for i, c in enumerate("ABCDEFGHIJKLMNOPQ")}

# Rótulos resumidos das faixas de renda (salário mínimo 2024 = R$1.412)
LABELS_RENDA = {
    1:"Sem renda", 2:"Até 1 SM", 3:"1–2 SM", 4:"2–3 SM",
    5:"3–4 SM", 6:"4–5 SM", 7:"5–6 SM", 8:"6–7 SM",
    9:"7–8 SM", 10:"8–9 SM", 11:"9–10 SM", 12:"10–11 SM",
    13:"11–12 SM", 14:"12–13 SM", 15:"13–14 SM", 16:"14–20 SM",
    17:">20 SM",
}

REGIOES = {
    "AC":"Norte","AM":"Norte","AP":"Norte","PA":"Norte",
    "RO":"Norte","RR":"Norte","TO":"Norte",
    "AL":"Nordeste","BA":"Nordeste","CE":"Nordeste","MA":"Nordeste",
    "PB":"Nordeste","PE":"Nordeste","PI":"Nordeste","RN":"Nordeste","SE":"Nordeste",
    "DF":"Centro-Oeste","GO":"Centro-Oeste","MS":"Centro-Oeste","MT":"Centro-Oeste",
    "ES":"Sudeste","MG":"Sudeste","RJ":"Sudeste","SP":"Sudeste",
    "PR":"Sul","RS":"Sul","SC":"Sul",
}
CORES_REGIAO = {"Norte":"#4E79A7","Nordeste":"#F28E2B","Centro-Oeste":"#E15759",
                "Sudeste":"#76B7B2","Sul":"#59A14F"}

NOTAS = ["NU_NOTA_CN","NU_NOTA_CH","NU_NOTA_LC","NU_NOTA_MT","NU_NOTA_REDACAO"]

# ─── 1. Agregar RESULTADOS por UF ────────────────────────────────────────────
print("Carregando RESULTADOS (nota geral por UF)...")
cols_res = ["SG_UF_PROVA","TP_PRESENCA_CN","TP_PRESENCA_CH","TP_PRESENCA_LC",
            "TP_PRESENCA_MT","TP_STATUS_REDACAO"] + NOTAS

soma_notas = {}   # UF → lista de nota_geral
n_res = 0

for chunk in pd.read_csv(RESULTADOS_CSV, chunksize=CHUNKSIZE,
                         usecols=cols_res, **LEITURA_KWARGS):
    mask = (
        (chunk["TP_PRESENCA_CN"] == 1) &
        (chunk["TP_PRESENCA_CH"] == 1) &
        (chunk["TP_PRESENCA_LC"] == 1) &
        (chunk["TP_PRESENCA_MT"] == 1) &
        (chunk["TP_STATUS_REDACAO"] != 6)
    )
    f = chunk[mask].copy()
    f["NOTA_GERAL"] = f[NOTAS].mean(axis=1)
    f = f.dropna(subset=["NOTA_GERAL", "SG_UF_PROVA"])
    n_res += len(f)
    for uf, grp in f.groupby("SG_UF_PROVA"):
        soma_notas.setdefault(uf, []).extend(grp["NOTA_GERAL"].tolist())
    print(f"  {n_res:,} registros processados...", end="\r")

print()
nota_uf = pd.DataFrame(
    {uf: {"nota_geral_mediana": np.median(vals), "n_resultados": len(vals)}
     for uf, vals in soma_notas.items()}
).T.reset_index().rename(columns={"index": "SG_UF_PROVA"})
nota_uf["nota_geral_mediana"] = nota_uf["nota_geral_mediana"].astype(float)
print(f"UFs com nota geral: {len(nota_uf)}")

# ─── 2. Agregar PARTICIPANTES por UF (mediana Q007) ──────────────────────────
print("\nCarregando PARTICIPANTES (renda Q007 por UF)...")
cols_par = ["SG_UF_PROVA", "Q007"]
soma_renda = {}
n_par = 0

for chunk in pd.read_csv(PARTICIPANTES_CSV, chunksize=CHUNKSIZE,
                         usecols=cols_par, **LEITURA_KWARGS):
    chunk = chunk.dropna(subset=["Q007", "SG_UF_PROVA"])
    chunk["Q007_ord"] = chunk["Q007"].map(MAP_RENDA)
    chunk = chunk.dropna(subset=["Q007_ord"])
    n_par += len(chunk)
    for uf, grp in chunk.groupby("SG_UF_PROVA"):
        soma_renda.setdefault(uf, []).extend(grp["Q007_ord"].tolist())
    print(f"  {n_par:,} registros processados...", end="\r")

print()
renda_uf = pd.DataFrame(
    {uf: {"renda_mediana": np.median(vals), "n_participantes": len(vals)}
     for uf, vals in soma_renda.items()}
).T.reset_index().rename(columns={"index": "SG_UF_PROVA"})
renda_uf["renda_mediana"] = renda_uf["renda_mediana"].astype(float)
print(f"UFs com dados de renda: {len(renda_uf)}")

# ─── 3. Merge UF-nível ───────────────────────────────────────────────────────
print("\nMerging dados UF-nível...")
df_uf = nota_uf.merge(renda_uf, on="SG_UF_PROVA").dropna()
df_uf["REGIAO"] = df_uf["SG_UF_PROVA"].map(REGIOES)
print(f"n UFs no merge: {len(df_uf)}")
print(df_uf[["SG_UF_PROVA","REGIAO","renda_mediana","nota_geral_mediana"]].to_string(index=False))

# ─── 4. Spearman ─────────────────────────────────────────────────────────────
print("\nCalculando correlação de Spearman...")
rho, p_val = stats.spearmanr(df_uf["renda_mediana"], df_uf["nota_geral_mediana"])
n = len(df_uf)
rejeita = p_val < 0.05

# Escala de interpretação (conforme specs v1)
def interpretar_rho(r):
    r = abs(r)
    if r < 0.20: return "Desprezível"
    if r < 0.40: return "Fraca"
    if r < 0.60: return "Moderada"
    if r < 0.80: return "Forte"
    return "Muito forte"

interp = interpretar_rho(rho)

print(f"\n--- Spearman (Renda × Nota Geral, nível UF) ---")
print(f"  ρ = {rho:.4f}")
print(f"  p = {p_val:.4e}")
print(f"  n = {n} UFs")
print(f"  Interpretação : {interp}")
print(f"  Bonferroni    : teste único — sem ajuste necessário")
print(f"  Decisão       : {'REJEITA H0' if rejeita else 'NÃO rejeita H0'} (α=0,05)")

# ─── 5. Salvar CSVs ──────────────────────────────────────────────────────────
print("\nSalvando resultados...")
df_uf.to_csv(os.path.join(DIR_CSV, "H2_dados_uf.csv"), index=False)
pd.DataFrame({
    "rho": [rho], "p_valor": [p_val], "n_ufs": [n],
    "rejeita_H0": [rejeita], "interpretacao": [interp],
}).to_csv(os.path.join(DIR_CSV, "H2_spearman_renda_desempenho.csv"), index=False)

# ─── 6. Gráfico 1 — Scatter UF: renda × nota_geral ──────────────────────────
print("\nGerando gráficos...")
fig, ax = plt.subplots(figsize=(11, 7))

for _, row in df_uf.iterrows():
    cor = CORES_REGIAO.get(row["REGIAO"], "gray")
    ax.scatter(row["renda_mediana"], row["nota_geral_mediana"],
               color=cor, s=90, zorder=3, edgecolors="white", linewidth=0.6)
    ax.annotate(
        row["SG_UF_PROVA"],
        (row["renda_mediana"], row["nota_geral_mediana"]),
        xytext=(4, 4), textcoords="offset points",
        fontsize=8, color="black"
    )

# Linha de tendência (regressão linear sobre postos — Spearman)
rx = df_uf["renda_mediana"].rank()
ry = df_uf["nota_geral_mediana"].rank()
coef = np.polyfit(rx, ry, 1)
x_line = np.linspace(rx.min(), rx.max(), 100)
y_line = np.polyval(coef, x_line)
# Converter postos de volta para escala original para a linha
x_orig = np.interp(x_line, sorted(rx), sorted(df_uf["renda_mediana"]))
y_orig = np.interp(y_line, sorted(ry), sorted(df_uf["nota_geral_mediana"]))
ax.plot(x_orig, y_orig, "--", color="#B5121B", linewidth=1.5,
        alpha=0.7, label=f"Tendência (ρ={rho:.3f})")

# Legenda de regiões
patches = [mpatches.Patch(color=c, label=r) for r, c in CORES_REGIAO.items()]
ax.legend(handles=patches, title="Região", fontsize=9, title_fontsize=9,
          loc="lower right")

# Eixo x: converter ordinal → label SM
x_ticks = sorted(df_uf["renda_mediana"].unique())
ax.set_xticks(x_ticks)
ax.set_xticklabels([LABELS_RENDA.get(int(t), str(t)) for t in x_ticks],
                   rotation=40, ha="right", fontsize=8)

ax.set_xlabel("Renda familiar mediana por UF (Q007)", fontsize=11)
ax.set_ylabel("Nota geral mediana por UF (média das 5 áreas)", fontsize=11)
ax.set_title(
    f"Renda × Desempenho Geral no ENEM 2024 — Nível UF (n={n})\n"
    f"ρ de Spearman = {rho:.3f}  |  p = {p_val:.2e}  |  {interp}",
    fontsize=12
)
ax.grid(alpha=0.25, linestyle="--")
ax.text(0.02, 0.97,
        "AVISO: correlação ecológica (UF-nível).\nNão equivale à correlação individual.",
        transform=ax.transAxes, fontsize=8, va="top", color="gray",
        bbox=dict(boxstyle="round,pad=0.3", fc="lightyellow", alpha=0.7))
plt.tight_layout()
p1 = os.path.join(DIR_PNG, "H2_scatter_renda_x_nota_geral_uf.png")
plt.savefig(p1, dpi=150)
plt.close()
print(f"  Salvo: {p1}")

# ─── 7. Gráfico 2 — UFs ranqueadas por renda, coloridas por nota_geral ───────
df_plot = df_uf.sort_values("renda_mediana").reset_index(drop=True)
fig, ax = plt.subplots(figsize=(13, 5))

norm = plt.Normalize(df_plot["nota_geral_mediana"].min(),
                      df_plot["nota_geral_mediana"].max())
cmap = plt.cm.RdYlGn
cores_bar = [cmap(norm(v)) for v in df_plot["nota_geral_mediana"]]

bars = ax.bar(range(len(df_plot)), df_plot["nota_geral_mediana"],
              color=cores_bar, edgecolor="white", linewidth=0.5)
ax.set_xticks(range(len(df_plot)))
ax.set_xticklabels(df_plot["SG_UF_PROVA"], rotation=45, ha="right", fontsize=9)
ax.set_ylabel("Nota geral mediana", fontsize=11)
ax.set_title(
    "Nota Geral Mediana por UF — ordenado pela Renda Mediana (Q007)\n"
    "Cor: gradiente verde=alta nota, vermelho=baixa nota",
    fontsize=11
)

# Anotação da renda
for i, row in df_plot.iterrows():
    ax.text(i, 0.5, LABELS_RENDA.get(int(row["renda_mediana"]), ""),
            ha="center", va="bottom", fontsize=6, color="white",
            rotation=90, fontweight="bold")

sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
sm.set_array([])
plt.colorbar(sm, ax=ax, label="Nota geral mediana", shrink=0.8)
ax.grid(axis="y", alpha=0.3, linestyle="--")
plt.tight_layout()
p2 = os.path.join(DIR_PNG, "H2_barras_uf_por_renda.png")
plt.savefig(p2, dpi=150)
plt.close()
print(f"  Salvo: {p2}")

# ─── Resumo final ────────────────────────────────────────────────────────────
print("\n" + "=" * 62)
print("RESUMO — H2: Spearman (Renda × Desempenho Geral, UF-nível)")
print("=" * 62)
print(f"  Teste         : Spearman rank correlation")
print(f"  ρ             : {rho:.4f}")
print(f"  p-valor       : {p_val:.4e}")
print(f"  n             : {n} UFs")
print(f"  Interpretação : {interp}")
print(f"  Bonferroni    : teste único — sem ajuste")
print(f"  Decisão       : {'REJEITA H0 — associação positiva significativa (p < 0,05)' if rejeita else 'NÃO rejeita H0'}")
print()
print("  Interpretação: UFs com maior renda familiar mediana tendem a")
print("  apresentar maior nota geral mediana no ENEM. Correlação de nível")
print("  ecológico (n=27 UFs) — pode superestimar efeitos individuais.")
print("=" * 62)
