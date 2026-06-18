"""
04_visualization.py
Visualizações — Análise de Correlação de Spearman ENEM 2024

Gráficos gerados (salvos em analise/graficos/, dpi=150):
  1. heatmap_correlacoes_notas.png
     Heatmap da matriz de Spearman entre as 5 notas (nível individual).

  2. heatmap_socioec_x_notas_uf.png
     Heatmap das correlações UF-nível entre indicadores socioeconômicos
     e cada nota (n=27 UFs).

  3. boxplot_notas_por_escola.png
     Boxplots das 5 notas por tipo de escola (TP_DEPENDENCIA_ADM_ESC).

  4. scatter_rank_CH_LC.png
     Dispersão de postos (ranks) para o par de maior ρ: CH × LC.

  5. scatter_rank_CN_MT.png
     Dispersão de postos para o par CN × MT (H4 do projeto).

  6. barplot_notas_uf.png
     Barras horizontais com nota mediana de Matemática por UF.

  7. scatter_uf_renda_x_cn.png
     Dispersão UF-nível: renda mediana × nota mediana de CN.

  8. scatter_uf_internet_x_cn.png
     Dispersão UF-nível: proporção com internet × nota mediana de CN.
"""

import os
import sys
import warnings
warnings.filterwarnings("ignore")

import matplotlib
matplotlib.use("Agg")   # backend não-interativo (sem janela gráfica)
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import pandas as pd
import numpy as np
from scipy import stats

if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ─── Caminhos ────────────────────────────────────────────────────────────────
BASE     = os.path.join(os.path.dirname(__file__), "..")
RESULTADOS = os.path.join(BASE, "DADOS", "RESULTADOS_2024.csv")
DIR_RES  = os.path.join(os.path.dirname(__file__), "resultados")
DIR_GRAF = os.path.join(os.path.dirname(__file__), "graficos")
os.makedirs(DIR_GRAF, exist_ok=True)

LEITURA_KWARGS = dict(sep=";", encoding="latin-1", low_memory=False)
CHUNKSIZE      = 50_000
DPI            = 150
AMOSTRA_SCATTER = 30_000   # pontos para scatter de ranks (30k é suficiente para visualizar)

NOTAS       = ["NU_NOTA_CN", "NU_NOTA_CH", "NU_NOTA_LC", "NU_NOTA_MT", "NU_NOTA_REDACAO"]
NOMES_NOTAS = ["CN", "CH", "LC", "MT", "Redação"]
LABEL_ESCOLA = {1: "Federal", 2: "Estadual", 3: "Municipal", 4: "Privada"}
CORES_ESCOLA = {"Federal": "#2196F3", "Estadual": "#FF9800",
                "Municipal": "#4CAF50", "Privada": "#9C27B0"}

# Paleta do projeto
PAL_HEATMAP     = "RdYlGn"
PAL_HEATMAP_NEG = "coolwarm"


# ─── Carregar dados necessários ───────────────────────────────────────────────

def carregar_notas_filtradas(n_amostra: int = None):
    """Carrega RESULTADOS filtrado; se n_amostra, retorna amostra aleatória."""
    cols = [
        "TP_PRESENCA_CN", "TP_PRESENCA_CH", "TP_PRESENCA_LC",
        "TP_PRESENCA_MT", "TP_STATUS_REDACAO", "TP_DEPENDENCIA_ADM_ESC",
        "SG_UF_PROVA"
    ] + NOTAS

    chunks = []
    for chunk in pd.read_csv(RESULTADOS, usecols=cols,
                             chunksize=CHUNKSIZE, **LEITURA_KWARGS):
        mask = (
            (chunk["TP_PRESENCA_CN"] == 1) &
            (chunk["TP_PRESENCA_CH"] == 1) &
            (chunk["TP_PRESENCA_LC"] == 1) &
            (chunk["TP_PRESENCA_MT"] == 1) &
            (chunk["TP_STATUS_REDACAO"] != 6)
        )
        chunks.append(chunk[mask])

    df = pd.concat(chunks, ignore_index=True)
    df["TIPO_ESCOLA"] = df["TP_DEPENDENCIA_ADM_ESC"].map(LABEL_ESCOLA)

    if n_amostra and len(df) > n_amostra:
        df = df.sample(n=n_amostra, random_state=42)
    return df


def carregar_csvs_resultados():
    """Carrega os CSVs gerados pelos scripts anteriores."""
    arqs = {
        "corr_notas":   "02_spearman_entre_notas.csv",
        "corr_uf":      "02_spearman_socioec_x_notas_uf.csv",
        "dados_uf":     "02_dados_agregados_uf.csv",
        "notas_uf":     "03_notas_por_uf.csv",
        "socioec_uf":   "03_socioec_por_uf.csv",
        "corr_escola":  "03_spearman_por_tipo_escola.csv",
    }
    out = {}
    for chave, nome in arqs.items():
        caminho = os.path.join(DIR_RES, nome)
        if os.path.exists(caminho):
            out[chave] = pd.read_csv(caminho)
        else:
            print(f"  AVISO: arquivo não encontrado — {nome}")
            out[chave] = None
    return out


# ─── Gráfico 1: Heatmap de correlações entre notas ───────────────────────────

def plot_heatmap_notas(df_corr: pd.DataFrame):
    """Heatmap 5×5 da matriz de Spearman entre notas (nível individual)."""
    # Constrói matriz
    matriz = pd.DataFrame(np.nan, index=NOMES_NOTAS, columns=NOMES_NOTAS)
    for _, row in df_corr.iterrows():
        matriz.loc[row["var1"], row["var2"]] = row["rho"]
        matriz.loc[row["var2"], row["var1"]] = row["rho"]
    for n in NOMES_NOTAS:
        matriz.loc[n, n] = 1.0

    fig, ax = plt.subplots(figsize=(7, 6))
    mask = np.zeros_like(matriz, dtype=bool)
    mask[np.triu_indices_from(mask, k=1)] = True   # oculta triângulo superior

    sns.heatmap(
        matriz, annot=True, fmt=".3f", cmap=PAL_HEATMAP,
        vmin=0.4, vmax=1.0, linewidths=0.5, linecolor="white",
        mask=mask, ax=ax, cbar_kws={"label": "ρ de Spearman"}
    )
    ax.set_title(
        "Matriz de Correlação de Spearman entre Notas\n"
        "ENEM 2024 — nível individual (n=2.962.302)",
        fontsize=12, pad=12
    )
    ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
    ax.set_yticklabels(ax.get_yticklabels(), rotation=0)
    plt.tight_layout()

    caminho = os.path.join(DIR_GRAF, "heatmap_correlacoes_notas.png")
    plt.savefig(caminho, dpi=DPI, bbox_inches="tight")
    plt.close()
    print(f"  Salvo: {caminho}")


# ─── Gráfico 2: Heatmap socioeconômico × notas (UF-nível) ────────────────────

def plot_heatmap_socioec(df_corr_uf: pd.DataFrame):
    """Heatmap 4×5 das correlações socioeconômicas × notas ao nível de UF."""
    ordem_vars = ["Renda (Q007)", "Escol. Pai (Q001)",
                  "Escol. Mãe (Q002)", "Internet (Q020)"]
    pivot = df_corr_uf.pivot_table(
        index="label_socioec", columns="nota", values="rho"
    ).reindex(index=ordem_vars, columns=NOMES_NOTAS)

    # Significância (Bonferroni)
    sig_pivot = df_corr_uf.pivot_table(
        index="label_socioec", columns="nota", values="sig_bonferroni"
    ).reindex(index=ordem_vars, columns=NOMES_NOTAS)
    annot = pivot.round(3).astype(str)
    for i, row in sig_pivot.iterrows():
        for j, sig in row.items():
            estrela = "*" if sig else ""
            annot.loc[i, j] = f"{pivot.loc[i, j]:.3f}{estrela}"

    fig, ax = plt.subplots(figsize=(9, 4))
    sns.heatmap(
        pivot, annot=annot, fmt="", cmap=PAL_HEATMAP_NEG,
        vmin=-0.2, vmax=1.0, linewidths=0.5, linecolor="white",
        ax=ax, cbar_kws={"label": "ρ de Spearman"}
    )
    ax.set_title(
        "Correlações Socioeconômicas × Notas (nível UF, n=27)\n"
        "* = significativo após correção de Bonferroni (α=0,05)",
        fontsize=11, pad=12
    )
    ax.set_xlabel("Área do ENEM", fontsize=10)
    ax.set_ylabel("Variável Socioeconômica", fontsize=10)
    ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
    ax.set_yticklabels(ax.get_yticklabels(), rotation=0)
    plt.tight_layout()

    caminho = os.path.join(DIR_GRAF, "heatmap_socioec_x_notas_uf.png")
    plt.savefig(caminho, dpi=DPI, bbox_inches="tight")
    plt.close()
    print(f"  Salvo: {caminho}")


# ─── Gráfico 3: Boxplots de notas por tipo de escola ─────────────────────────

def plot_boxplot_escola(df: pd.DataFrame):
    """
    Boxplots das 5 notas por tipo de escola.
    Usa amostra do dataset completo para velocidade; estatísticas são representativas.
    """
    df_plot = df[df["TIPO_ESCOLA"].notna()].copy()
    fig, axes = plt.subplots(1, 5, figsize=(18, 6), sharey=False)
    ordem_escola = ["Estadual", "Municipal", "Federal", "Privada"]

    for ax, nota, nome in zip(axes, NOTAS, NOMES_NOTAS):
        dados = [
            df_plot.loc[df_plot["TIPO_ESCOLA"] == e, nota].dropna().values
            for e in ordem_escola
        ]
        cores = [CORES_ESCOLA[e] for e in ordem_escola]
        bp = ax.boxplot(dados, patch_artist=True, widths=0.6,
                        medianprops={"color": "black", "linewidth": 2},
                        flierprops={"marker": ".", "markersize": 1,
                                    "alpha": 0.3, "color": "gray"})
        for patch, cor in zip(bp["boxes"], cores):
            patch.set_facecolor(cor)
            patch.set_alpha(0.75)

        ax.set_title(nome, fontsize=12, fontweight="bold")
        ax.set_xticks(range(1, len(ordem_escola) + 1))
        ax.set_xticklabels(ordem_escola, rotation=30, ha="right", fontsize=9)
        ax.set_ylabel("Nota" if ax == axes[0] else "", fontsize=9)
        ax.yaxis.grid(True, linestyle="--", alpha=0.6)

    fig.suptitle(
        "Distribuição das Notas por Tipo de Escola — ENEM 2024\n"
        "(Apenas participantes presentes; escola vinculada via Censo Escolar 2024)",
        fontsize=12, y=1.01
    )
    plt.tight_layout()

    caminho = os.path.join(DIR_GRAF, "boxplot_notas_por_escola.png")
    plt.savefig(caminho, dpi=DPI, bbox_inches="tight")
    plt.close()
    print(f"  Salvo: {caminho}")


# ─── Gráfico 4: Scatter de ranks — CH × LC ────────────────────────────────────

def plot_scatter_rank(df: pd.DataFrame, col1: str, col2: str,
                      nome1: str, nome2: str, arquivo: str):
    """
    Scatter plot dos postos (ranks) de dois escores.
    Usa amostra aleatória (AMOSTRA_SCATTER) para não sobrecarregar o plot.
    """
    df_s = df[[col1, col2]].dropna()
    if len(df_s) > AMOSTRA_SCATTER:
        df_s = df_s.sample(n=AMOSTRA_SCATTER, random_state=42)

    rho, p = stats.spearmanr(df_s[col1], df_s[col2])

    # Calcula ranks dentro da amostra
    df_s = df_s.copy()
    df_s["rank1"] = df_s[col1].rank(method="average") / len(df_s)
    df_s["rank2"] = df_s[col2].rank(method="average") / len(df_s)

    fig, ax = plt.subplots(figsize=(6, 6))
    ax.scatter(df_s["rank1"], df_s["rank2"],
               alpha=0.10, s=4, color="#1565C0", rasterized=True)

    # Linha de tendência nos ranks
    m, b = np.polyfit(df_s["rank1"], df_s["rank2"], 1)
    x_line = np.array([0, 1])
    ax.plot(x_line, m * x_line + b, "r-", linewidth=2, label=f"ρ={rho:.3f}")

    ax.set_xlabel(f"Posto relativo — {nome1}", fontsize=11)
    ax.set_ylabel(f"Posto relativo — {nome2}", fontsize=11)
    ax.set_title(
        f"Dispersão de Postos: {nome1} × {nome2}\n"
        f"ENEM 2024 — ρ={rho:.3f}, p<0,001 (amostra: {AMOSTRA_SCATTER:,})",
        fontsize=11
    )
    ax.legend(fontsize=10)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter(xmax=1))
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=1))
    ax.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()

    caminho = os.path.join(DIR_GRAF, arquivo)
    plt.savefig(caminho, dpi=DPI, bbox_inches="tight")
    plt.close()
    print(f"  Salvo: {caminho}")


# ─── Gráfico 5: Barras horizontais — nota MT por UF ──────────────────────────

def plot_barplot_uf(df_uf: pd.DataFrame):
    """Barras horizontais com nota mediana de Matemática por UF, coloridas por região."""
    CORES_REGIAO = {
        "Norte":        "#FF7043",
        "Nordeste":     "#FFA726",
        "Centro-Oeste": "#66BB6A",
        "Sudeste":      "#42A5F5",
        "Sul":          "#7E57C2",
    }
    df_plot = df_uf.sort_values("MED_NU_NOTA_MT")
    cores   = df_plot["REGIAO"].map(CORES_REGIAO).fillna("gray")

    fig, ax = plt.subplots(figsize=(10, 9))
    bars = ax.barh(df_plot["SG_UF_PROVA"], df_plot["MED_NU_NOTA_MT"],
                   color=cores, alpha=0.85, edgecolor="white")

    # Anotações
    for bar, val in zip(bars, df_plot["MED_NU_NOTA_MT"]):
        ax.text(val + 1, bar.get_y() + bar.get_height() / 2,
                f"{val:.0f}", va="center", fontsize=8)

    ax.set_xlabel("Nota Mediana — Matemática", fontsize=11)
    ax.set_title("Nota Mediana de Matemática por UF — ENEM 2024\n"
                 "(Participantes presentes, primeira aplicação)", fontsize=11)
    ax.axvline(df_plot["MED_NU_NOTA_MT"].median(), color="red",
               linestyle="--", linewidth=1.5, label="Mediana nacional")
    ax.legend(fontsize=9)

    # Legenda de regiões
    handles = [plt.Rectangle((0, 0), 1, 1, fc=c, alpha=0.85)
               for c in CORES_REGIAO.values()]
    ax.legend(handles, CORES_REGIAO.keys(), title="Região",
              loc="lower right", fontsize=8, title_fontsize=8)
    ax.grid(True, axis="x", linestyle="--", alpha=0.4)
    plt.tight_layout()

    caminho = os.path.join(DIR_GRAF, "barplot_notas_uf.png")
    plt.savefig(caminho, dpi=DPI, bbox_inches="tight")
    plt.close()
    print(f"  Salvo: {caminho}")


# ─── Gráfico 6/7: Scatter UF-nível (renda/internet × CN) ─────────────────────

def plot_scatter_uf(df_uf: pd.DataFrame, col_x: str, col_y: str,
                    label_x: str, label_y: str, arquivo: str, titulo: str):
    """Scatter plot UF-nível com rótulo de cada UF."""
    df_s = df_uf[[col_x, col_y, "SG_UF_PROVA", "REGIAO"]].dropna()
    rho, p = stats.spearmanr(df_s[col_x], df_s[col_y])

    CORES_REGIAO = {
        "Norte": "#FF7043", "Nordeste": "#FFA726",
        "Centro-Oeste": "#66BB6A", "Sudeste": "#42A5F5", "Sul": "#7E57C2",
    }
    cores = df_s["REGIAO"].map(CORES_REGIAO).fillna("gray")

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.scatter(df_s[col_x], df_s[col_y], c=cores, s=70,
               alpha=0.85, edgecolors="white", linewidths=0.5, zorder=3)

    for _, row in df_s.iterrows():
        ax.annotate(
            row["SG_UF_PROVA"],
            (row[col_x], row[col_y]),
            fontsize=7, ha="left", va="bottom",
            xytext=(2, 2), textcoords="offset points"
        )

    # Linha de tendência
    m, b = np.polyfit(df_s[col_x], df_s[col_y], 1)
    x_range = np.linspace(df_s[col_x].min(), df_s[col_x].max(), 100)
    ax.plot(x_range, m * x_range + b, "r--", linewidth=1.5,
            label=f"ρ={rho:.3f} (p={p:.4f})")

    # Legenda de regiões
    handles = [plt.scatter([], [], c=c, s=50, label=r, alpha=0.85)
               for r, c in CORES_REGIAO.items()]
    ax.legend(handles=handles + [plt.Line2D([0], [0], color="r", ls="--",
                                             label=f"ρ={rho:.3f}")],
              fontsize=8, title="Região", title_fontsize=8)

    ax.set_xlabel(label_x, fontsize=11)
    ax.set_ylabel(label_y, fontsize=11)
    ax.set_title(titulo, fontsize=11)
    ax.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()

    caminho = os.path.join(DIR_GRAF, arquivo)
    plt.savefig(caminho, dpi=DPI, bbox_inches="tight")
    plt.close()
    print(f"  Salvo: {caminho}")


# ─── Principal ────────────────────────────────────────────────────────────────

def main():
    print("=" * 70)
    print("ENEM 2024 — Geração de Visualizações")
    print("=" * 70)

    # Carrega CSVs dos scripts anteriores
    print("\n[1/3] Carregando resultados dos scripts anteriores...")
    dados = carregar_csvs_resultados()

    # Carrega dataset de notas para boxplot e scatter
    print("\n[2/3] Carregando RESULTADOS (dataset completo filtrado)...")
    df_res = carregar_notas_filtradas()
    print(f"  → {len(df_res):,} registros filtrados")

    print("\n[3/3] Gerando gráficos...")

    # 1. Heatmap correlações entre notas
    print("\n  [1/8] Heatmap — correlações entre notas")
    if dados["corr_notas"] is not None:
        plot_heatmap_notas(dados["corr_notas"])

    # 2. Heatmap socioeconômico × notas (UF-nível)
    print("  [2/8] Heatmap — socioeconômico × notas (UF-nível)")
    if dados["corr_uf"] is not None:
        plot_heatmap_socioec(dados["corr_uf"])

    # 3. Boxplot por tipo de escola
    print("  [3/8] Boxplots — notas por tipo de escola")
    plot_boxplot_escola(df_res)

    # 4. Scatter de ranks — CH × LC (maior ρ)
    print("  [4/8] Scatter de postos — CH × LC")
    plot_scatter_rank(df_res, "NU_NOTA_CH", "NU_NOTA_LC",
                      "Ciências Humanas", "Linguagens e Códigos",
                      "scatter_rank_CH_LC.png")

    # 5. Scatter de ranks — CN × MT (H4)
    print("  [5/8] Scatter de postos — CN × MT")
    plot_scatter_rank(df_res, "NU_NOTA_CN", "NU_NOTA_MT",
                      "Ciências da Natureza", "Matemática",
                      "scatter_rank_CN_MT.png")

    # 6. Barplot de notas por UF
    print("  [6/8] Barplot — nota MT por UF")
    if dados["notas_uf"] is not None:
        plot_barplot_uf(dados["notas_uf"])

    # 7/8. Scatter UF-nível
    if dados["dados_uf"] is not None:
        df_uf_data = dados["dados_uf"]
        df_notas_uf = dados["notas_uf"] if dados["notas_uf"] is not None else pd.DataFrame()

        if "MED_NU_NOTA_CN" not in df_uf_data.columns and not df_notas_uf.empty:
            df_uf_data = pd.merge(df_uf_data, df_notas_uf[
                ["SG_UF_PROVA", "MED_NU_NOTA_CN", "REGIAO"]
            ], on="SG_UF_PROVA", how="left")
        elif "MED_NU_NOTA_CN" in df_uf_data.columns:
            # já tem a coluna; adicionar REGIAO de socioec_uf se necessário
            if "REGIAO" not in df_uf_data.columns and dados["socioec_uf"] is not None:
                reg_map = dados["socioec_uf"][["SG_UF_PROVA", "REGIAO"]]
                df_uf_data = pd.merge(df_uf_data, reg_map, on="SG_UF_PROVA", how="left")

        print("  [7/8] Scatter UF — renda mediana × nota CN")
        if "Q007_mediana" in df_uf_data.columns and "MED_NU_NOTA_CN" in df_uf_data.columns:
            plot_scatter_uf(
                df_uf_data, "Q007_mediana", "MED_NU_NOTA_CN",
                "Renda familiar mediana por UF (Q007 ordinal)",
                "Nota mediana de CN por UF",
                "scatter_uf_renda_x_cn.png",
                "Renda × Nota CN por UF (n=27)\nEnem 2024 — correlação ecológica"
            )

        print("  [8/8] Scatter UF — proporção com internet × nota CN")
        if "Q020_proporcao" in df_uf_data.columns and "MED_NU_NOTA_CN" in df_uf_data.columns:
            plot_scatter_uf(
                df_uf_data, "Q020_proporcao", "MED_NU_NOTA_CN",
                "Proporção com internet em casa por UF (Q020)",
                "Nota mediana de CN por UF",
                "scatter_uf_internet_x_cn.png",
                "Internet × Nota CN por UF (n=27)\nEnem 2024 — correlação ecológica"
            )

    # Listar arquivos gerados
    graficos_gerados = [f for f in os.listdir(DIR_GRAF) if f.endswith(".png")]
    print(f"\n{'=' * 70}")
    print(f"GRAFICOS GERADOS ({len(graficos_gerados)} arquivos em analise/graficos/):")
    for g in sorted(graficos_gerados):
        tamanho = os.path.getsize(os.path.join(DIR_GRAF, g)) / 1024
        print(f"  {g} ({tamanho:.0f} KB)")
    print("=" * 70)


if __name__ == "__main__":
    main()
