"""
H1 — Kruskal-Wallis: nota de Redação por região (ENEM 2024)
H0: as distribuições da nota de Redação são iguais nas 5 regiões.
H1: pelo menos uma região tem distribuição diferente.
"""
import sys
import os
import pandas as pd
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ─── Caminhos ────────────────────────────────────────────────────────────────
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RESULTADOS_CSV  = os.path.join(ROOT, "DADOS", "RESULTADOS_2024.csv")
DIR_CSV = os.path.join(ROOT, "analise", "v2", "resultados")
DIR_PNG = os.path.join(ROOT, "analise", "v2", "graficos")
os.makedirs(DIR_CSV, exist_ok=True)
os.makedirs(DIR_PNG, exist_ok=True)

CHUNKSIZE = 50_000
LEITURA_KWARGS = dict(sep=";", encoding="latin-1", low_memory=False)

# ─── Mapeamento UF → Região ──────────────────────────────────────────────────
REGIOES = {
    "AC":"Norte","AM":"Norte","AP":"Norte","PA":"Norte",
    "RO":"Norte","RR":"Norte","TO":"Norte",
    "AL":"Nordeste","BA":"Nordeste","CE":"Nordeste","MA":"Nordeste",
    "PB":"Nordeste","PE":"Nordeste","PI":"Nordeste","RN":"Nordeste","SE":"Nordeste",
    "DF":"Centro-Oeste","GO":"Centro-Oeste","MS":"Centro-Oeste","MT":"Centro-Oeste",
    "ES":"Sudeste","MG":"Sudeste","RJ":"Sudeste","SP":"Sudeste",
    "PR":"Sul","RS":"Sul","SC":"Sul",
}
ORDEM = ["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"]
CORES  = {"Norte":"#4E79A7","Nordeste":"#F28E2B","Centro-Oeste":"#E15759",
           "Sudeste":"#76B7B2","Sul":"#59A14F"}

# ─── 1. Carregar dados ───────────────────────────────────────────────────────
print("Carregando RESULTADOS em chunks (filtro de presença)...")
cols = ["SG_UF_PROVA","TP_PRESENCA_CN","TP_PRESENCA_CH","TP_PRESENCA_LC",
        "TP_PRESENCA_MT","TP_STATUS_REDACAO","NU_NOTA_REDACAO"]

partes = []
total = 0
for chunk in pd.read_csv(RESULTADOS_CSV, chunksize=CHUNKSIZE,
                         usecols=cols, **LEITURA_KWARGS):
    mask = (
        (chunk["TP_PRESENCA_CN"] == 1) &
        (chunk["TP_PRESENCA_CH"] == 1) &
        (chunk["TP_PRESENCA_LC"] == 1) &
        (chunk["TP_PRESENCA_MT"] == 1) &
        (chunk["TP_STATUS_REDACAO"] != 6)
    )
    f = chunk[mask].copy()
    f["REGIAO"] = f["SG_UF_PROVA"].map(REGIOES)
    f = f.dropna(subset=["NU_NOTA_REDACAO", "REGIAO"])
    f = f[f["NU_NOTA_REDACAO"] > 0]
    partes.append(f[["REGIAO", "NU_NOTA_REDACAO"]])
    total += len(f)
    print(f"  {total:,} registros válidos...", end="\r")

print()
df = pd.concat(partes, ignore_index=True)
print(f"Total final: {len(df):,} registros\n")

# ─── 2. Estatísticas descritivas ─────────────────────────────────────────────
print("Calculando estatísticas descritivas por região...")
desc = (
    df.groupby("REGIAO")["NU_NOTA_REDACAO"]
    .agg(n="count", mediana="median", media="mean", dp="std",
         minimo="min", maximo="max")
    .reindex(ORDEM)
    .round(2)
)
print("\n--- Estatísticas descritivas por região ---")
print(desc.to_string())

# ─── 3. Kruskal-Wallis ───────────────────────────────────────────────────────
print("\nCalculando Kruskal-Wallis...")
grupos = [df[df["REGIAO"] == r]["NU_NOTA_REDACAO"].values for r in ORDEM]
H_stat, p_val = stats.kruskal(*grupos)
rejeita = p_val < 0.05

print(f"\n--- Kruskal-Wallis ---")
print(f"  H = {H_stat:.4f}")
print(f"  p = {p_val:.4e}")
print(f"  Decisão (α=0,05): {'REJEITA H0' if rejeita else 'NÃO rejeita H0'}")

# ─── 4. Dunn post-hoc (se H0 rejeitada) ─────────────────────────────────────
dunn_df = None
if rejeita:
    print("\nCalculando Dunn post-hoc com correção Bonferroni...")
    try:
        import scikit_posthocs as sp
    except ImportError:
        print("  Instalando scikit-posthocs...")
        os.system("pip install scikit-posthocs")
        import scikit_posthocs as sp

    # Amostra estratificada por região (50k/região → 250k total)
    # Usamos API de listas do posthoc_dunn para evitar problemas de índice
    AMOSTRA_POR_REGIAO = 50_000
    amostras_dunn = []
    n_total_sample = 0
    for r in ORDEM:
        grp = df[df["REGIAO"] == r]["NU_NOTA_REDACAO"]
        n_s = min(len(grp), AMOSTRA_POR_REGIAO)
        amostras_dunn.append(grp.sample(n_s, random_state=42).values)
        n_total_sample += n_s
    print(f"  Amostra para Dunn: {n_total_sample:,} registros "
          f"(máx {AMOSTRA_POR_REGIAO:,}/região)")

    dunn_df = sp.posthoc_dunn(amostras_dunn, p_adjust="bonferroni")
    # Renomeia índice/colunas para os nomes das regiões
    dunn_df.index   = ORDEM
    dunn_df.columns = ORDEM
    print("\n--- Dunn post-hoc — p-valores (Bonferroni) ---")
    print(dunn_df.round(4).to_string())

# ─── 5. Salvar CSVs ──────────────────────────────────────────────────────────
print("\nSalvando resultados...")
desc.reset_index().to_csv(
    os.path.join(DIR_CSV, "H1_descritiva_por_regiao.csv"), index=False)

pd.DataFrame({
    "H_estatistica": [H_stat],
    "p_valor": [p_val],
    "rejeita_H0": [rejeita],
    "n_total": [len(df)],
}).to_csv(os.path.join(DIR_CSV, "H1_kruskal_redacao_regiao.csv"), index=False)

if dunn_df is not None:
    dunn_df.to_csv(os.path.join(DIR_CSV, "H1_dunn_posthoc.csv"))

# ─── 6. Gráfico 1 — Boxplot por região ───────────────────────────────────────
print("\nGerando gráficos...")
fig, ax = plt.subplots(figsize=(11, 6))

bp = ax.boxplot(
    grupos, patch_artist=True, showfliers=False,
    medianprops=dict(color="black", linewidth=2),
    whiskerprops=dict(linewidth=1.5),
    capprops=dict(linewidth=1.5),
    boxprops=dict(linewidth=1.5),
)
for patch, r in zip(bp["boxes"], ORDEM):
    patch.set_facecolor(CORES[r])
    patch.set_alpha(0.82)

ax.set_xticks(range(1, 6))
ax.set_xticklabels(ORDEM, fontsize=12)
ax.set_ylabel("Nota na Redação", fontsize=12)
ax.set_title(
    "Distribuição da Nota de Redação por Região — ENEM 2024\n"
    f"Kruskal-Wallis H={H_stat:.1f}, p={p_val:.2e}  "
    f"({'H0 rejeitada' if rejeita else 'H0 não rejeitada'})",
    fontsize=12
)
ax.grid(axis="y", alpha=0.3, linestyle="--")

for i, (g, r) in enumerate(zip(grupos, ORDEM), 1):
    med = np.median(g)
    n   = len(g)
    ax.text(i, med + 6, f"{med:.0f}", ha="center", va="bottom",
            fontsize=9, fontweight="bold")
    ax.text(i, ax.get_ylim()[0] - 18, f"n={n/1e3:.0f}k",
            ha="center", va="top", fontsize=8, color="gray")

plt.tight_layout()
p1 = os.path.join(DIR_PNG, "H1_boxplot_redacao_regiao.png")
plt.savefig(p1, dpi=150)
plt.close()
print(f"  Salvo: {p1}")

# ─── 7. Gráfico 2 — Heatmap Dunn ─────────────────────────────────────────────
if dunn_df is not None:
    fig, ax = plt.subplots(figsize=(7, 6))
    mask = np.triu(np.ones_like(dunn_df.values, dtype=bool), k=0)

    sns.heatmap(
        dunn_df, annot=True, fmt=".4f", cmap="RdYlGn_r",
        vmin=0, vmax=0.10, ax=ax, mask=mask,
        linewidths=0.5, annot_kws={"size": 9},
        cbar_kws={"label": "p-valor ajustado (Bonferroni)"}
    )
    # Marcadores de significância
    for i in range(len(ORDEM)):
        for j in range(len(ORDEM)):
            if i > j and dunn_df.iloc[i, j] < 0.05:
                ax.text(j + 0.5, i + 0.82, "✱", ha="center",
                        va="center", fontsize=14, color="white", fontweight="bold")

    ax.set_title(
        "Dunn Post-hoc — p-valores ajustados (Bonferroni)\n"
        "✱ = p < 0,05  (triângulo inferior)",
        fontsize=11
    )
    plt.tight_layout()
    p2 = os.path.join(DIR_PNG, "H1_heatmap_dunn.png")
    plt.savefig(p2, dpi=150)
    plt.close()
    print(f"  Salvo: {p2}")

# ─── Resumo final ────────────────────────────────────────────────────────────
print("\n" + "=" * 62)
print("RESUMO — H1: Kruskal-Wallis (Nota de Redação × Região)")
print("=" * 62)
print(f"  Teste        : Kruskal-Wallis H")
print(f"  H estatístico: {H_stat:.4f}")
print(f"  p-valor      : {p_val:.4e}")
print(f"  n total      : {len(df):,}")
print(f"  Decisão      : {'REJEITA H0 — distribuições diferem entre regiões (p < 0,05)' if rejeita else 'NÃO rejeita H0'}")
print()
print("  Medianas por região:")
for r in ORDEM:
    row = desc.loc[r]
    print(f"    {r:15s}: mediana={row['mediana']:.1f}  "
          f"média={row['media']:.1f}  n={int(row['n']):,}")
if dunn_df is not None:
    sig_pairs = [(ORDEM[i], ORDEM[j])
                 for i in range(len(ORDEM))
                 for j in range(i)
                 if dunn_df.iloc[i, j] < 0.05]
    print(f"\n  Pares com diferença significativa (Dunn, Bonferroni): "
          f"{len(sig_pairs)}/10")
    for a, b in sig_pairs:
        print(f"    {a} × {b}  p={dunn_df.loc[a, b]:.4f}")
print("=" * 62)
