"""
02_spearman_analysis.py
Análise de Correlação de Spearman — ENEM 2024

ESTRATÉGIA DE ANÁLISE (imposta pela restrição LGPD):
  Os arquivos PARTICIPANTES_2024 e RESULTADOS_2024 não têm chave de ligação,
  portanto a análise é dividida em dois níveis:

  [A] Nível INDIVIDUAL — Correlações entre notas (dentro de RESULTADOS)
      Spearman entre NU_NOTA_CN, CH, LC, MT, REDACAO
      N ≈ 1,4 milhão de participantes presentes.
      Hipóteses testadas: H4 (MT×CN) e H5 (Redação vs. áreas objetivas).

  [B] Nível AGREGADO por UF — Correlações socioeconômicas × notas
      Para cada UF (n=27), calcula-se a mediana dos indicadores socioeconômicos
      (Q007/renda, Q001/escolaridade pai, Q002/escolaridade mãe, Q020/internet)
      em PARTICIPANTES e a mediana das notas em RESULTADOS.
      Spearman entre os 27 pares UF-nível.
      Hipóteses testadas: H1 (renda), H2 (escolaridade mãe), H3 (internet).

  NOTA: Correlações ecológicas (nível UF) tendem a ser maiores que correlações
  individuais (falácia ecológica). Os resultados devem ser interpretados com
  cautela e o nível de análise deve ser explicitamente declarado no relatório.

Critérios de interpretação de |ρ| (tabela do projeto):
  < 0,20  Desprezível
  0,20–0,39  Fraca
  0,40–0,59  Moderada
  0,60–0,79  Forte
  ≥ 0,80  Muito forte

Correção de Bonferroni aplicada em cada família de testes.
"""

import os
import sys
import pandas as pd
import numpy as np
from scipy import stats
from itertools import combinations

if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ─── Caminhos ────────────────────────────────────────────────────────────────
BASE = os.path.join(os.path.dirname(__file__), "..")
PARTICIPANTES = os.path.join(BASE, "DADOS", "PARTICIPANTES_2024.csv")
RESULTADOS    = os.path.join(BASE, "DADOS", "RESULTADOS_2024.csv")
DIR_RES       = os.path.join(os.path.dirname(__file__), "resultados")
os.makedirs(DIR_RES, exist_ok=True)

LEITURA_KWARGS = dict(sep=";", encoding="latin-1", low_memory=False)
CHUNKSIZE      = 50_000
ALPHA          = 0.05

# Mapeamentos ordinais (mesmos do script 01)
MAP_ESCOLARIDADE = {"A": 1, "B": 2, "C": 3, "D": 4, "E": 5, "F": 6, "G": 7, "H": np.nan}
MAP_RENDA        = {c: i + 1 for i, c in enumerate("ABCDEFGHIJKLMNOPQ")}
MAP_INTERNET     = {"A": 0, "B": 1}

NOTAS = ["NU_NOTA_CN", "NU_NOTA_CH", "NU_NOTA_LC", "NU_NOTA_MT", "NU_NOTA_REDACAO"]
NOMES_NOTAS = ["CN", "CH", "LC", "MT", "Redação"]

SOCIOEC_VARS = ["Q007_num", "Q001_num", "Q002_num", "Q020_num"]
NOMES_SOCIOEC = {
    "Q007_num": "Renda (Q007)",
    "Q001_num": "Escol. Pai (Q001)",
    "Q002_num": "Escol. Mãe (Q002)",
    "Q020_num": "Internet (Q020)",
}


# ─── Funções auxiliares ───────────────────────────────────────────────────────

def interpretar_rho(rho: float) -> str:
    """Classifica o valor absoluto de ρ segundo tabela do projeto."""
    v = abs(rho)
    if v < 0.20:
        return "Desprezível"
    elif v < 0.40:
        return "Fraca"
    elif v < 0.60:
        return "Moderada"
    elif v < 0.80:
        return "Forte"
    else:
        return "Muito forte"


def bonferroni_alpha(alpha: float, n_testes: int) -> float:
    """Retorna o nível de significância ajustado por Bonferroni."""
    return alpha / n_testes


def calcular_spearman(x: pd.Series, y: pd.Series) -> dict:
    """Calcula ρ de Spearman e p-valor removendo NaN nos dois vetores."""
    mascara = x.notna() & y.notna()
    x_valido, y_valido = x[mascara], y[mascara]
    rho, p = stats.spearmanr(x_valido, y_valido)
    return {"rho": rho, "p_valor": p, "n": int(mascara.sum())}


# ─── PARTE A: Correlações entre notas (nível individual) ─────────────────────

def carregar_notas_individual():
    """
    Lê RESULTADOS em chunks, filtra presentes e redação não anulada,
    retorna apenas as 5 colunas de notas. O filtro reduz o dataset de ~4,3 M
    para ~1,4 M registros.
    """
    print("  Lendo RESULTADOS em chunks...")
    cols_leitura = [
        "TP_PRESENCA_CN", "TP_PRESENCA_CH", "TP_PRESENCA_LC", "TP_PRESENCA_MT",
        "TP_STATUS_REDACAO"
    ] + NOTAS

    chunks = []
    total_lido = 0
    total_filtrado = 0
    for chunk in pd.read_csv(RESULTADOS, usecols=cols_leitura,
                             chunksize=CHUNKSIZE, **LEITURA_KWARGS):
        total_lido += len(chunk)
        mascara = (
            (chunk["TP_PRESENCA_CN"] == 1) &
            (chunk["TP_PRESENCA_CH"] == 1) &
            (chunk["TP_PRESENCA_LC"] == 1) &
            (chunk["TP_PRESENCA_MT"] == 1) &
            (chunk["TP_STATUS_REDACAO"] != 6)
        )
        filtrado = chunk.loc[mascara, NOTAS]
        total_filtrado += len(filtrado)
        chunks.append(filtrado)

    df = pd.concat(chunks, ignore_index=True)
    print(f"  → Lidos: {total_lido:,}  |  Após filtro: {total_filtrado:,} ({total_filtrado/total_lido*100:.1f}%)")
    return df


def analisar_correlacoes_notas(df_notas: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula Spearman para todos os pares de notas.
    Aplica correção de Bonferroni sobre as 10 combinações possíveis.
    """
    pares = list(combinations(range(len(NOTAS)), 2))
    n_testes = len(pares)
    alpha_ajustado = bonferroni_alpha(ALPHA, n_testes)
    print(f"  Total de pares testados: {n_testes}")
    print(f"  Alpha ajustado (Bonferroni): {alpha_ajustado:.5f}")

    resultados = []
    for i, j in pares:
        col_i, col_j = NOTAS[i], NOTAS[j]
        res = calcular_spearman(df_notas[col_i], df_notas[col_j])
        res["var1"] = NOMES_NOTAS[i]
        res["var2"] = NOMES_NOTAS[j]
        res["sig_bonferroni"] = res["p_valor"] < alpha_ajustado
        res["interpretacao"] = interpretar_rho(res["rho"])
        resultados.append(res)

    df_res = pd.DataFrame(resultados)[
        ["var1", "var2", "rho", "p_valor", "sig_bonferroni", "interpretacao", "n"]
    ]
    df_res = df_res.sort_values("rho", ascending=False)
    return df_res, alpha_ajustado


def imprimir_matriz_notas(df_res: pd.DataFrame):
    """Imprime a matriz de correlação entre as notas."""
    print("\n  Matriz de correlação de Spearman (notas individuais):")
    matriz = pd.DataFrame(np.nan, index=NOMES_NOTAS, columns=NOMES_NOTAS)
    for _, row in df_res.iterrows():
        matriz.loc[row["var1"], row["var2"]] = row["rho"]
        matriz.loc[row["var2"], row["var1"]] = row["rho"]
    for n in NOMES_NOTAS:
        matriz.loc[n, n] = 1.0
    print(matriz.round(3).to_string())


# ─── PARTE B: Correlações socioeconômicas × notas (nível UF) ─────────────────

def agregar_participantes_por_uf():
    """
    Lê PARTICIPANTES em chunks e calcula medianas/proporções por UF.
    Retorna DataFrame com 27 linhas (uma por UF).
    """
    print("  Lendo PARTICIPANTES em chunks e agregando por UF...")
    cols = ["SG_UF_PROVA", "Q001", "Q002", "Q007", "Q020"]
    acumulador = []

    for chunk in pd.read_csv(PARTICIPANTES, usecols=cols,
                             chunksize=CHUNKSIZE, **LEITURA_KWARGS):
        chunk["Q001_num"] = chunk["Q001"].map(MAP_ESCOLARIDADE)
        chunk["Q002_num"] = chunk["Q002"].map(MAP_ESCOLARIDADE)
        chunk["Q007_num"] = chunk["Q007"].map(MAP_RENDA)
        chunk["Q020_num"] = chunk["Q020"].map(MAP_INTERNET)
        acumulador.append(chunk[["SG_UF_PROVA", "Q001_num", "Q002_num",
                                  "Q007_num", "Q020_num"]])

    df = pd.concat(acumulador, ignore_index=True)
    agg = df.groupby("SG_UF_PROVA").agg(
        Q001_mediana=("Q001_num", "median"),
        Q002_mediana=("Q002_num", "median"),
        Q007_mediana=("Q007_num", "median"),
        Q020_proporcao=("Q020_num", "mean"),
        n_part=("Q007_num", "count"),
    ).reset_index()
    print(f"  → {len(agg)} UFs agregadas de {len(df):,} participantes")
    return agg


def agregar_resultados_por_uf():
    """
    Lê RESULTADOS em chunks, filtra presentes e calcula mediana de notas por UF.
    """
    print("  Lendo RESULTADOS em chunks e agregando por UF...")
    cols_leitura = [
        "SG_UF_PROVA", "TP_PRESENCA_CN", "TP_PRESENCA_CH",
        "TP_PRESENCA_LC", "TP_PRESENCA_MT", "TP_STATUS_REDACAO"
    ] + NOTAS
    acumulador = []

    for chunk in pd.read_csv(RESULTADOS, usecols=cols_leitura,
                             chunksize=CHUNKSIZE, **LEITURA_KWARGS):
        mascara = (
            (chunk["TP_PRESENCA_CN"] == 1) &
            (chunk["TP_PRESENCA_CH"] == 1) &
            (chunk["TP_PRESENCA_LC"] == 1) &
            (chunk["TP_PRESENCA_MT"] == 1) &
            (chunk["TP_STATUS_REDACAO"] != 6)
        )
        filtrado = chunk.loc[mascara, ["SG_UF_PROVA"] + NOTAS]
        acumulador.append(filtrado)

    df = pd.concat(acumulador, ignore_index=True)
    agg = df.groupby("SG_UF_PROVA")[NOTAS].median().reset_index()
    agg.columns = ["SG_UF_PROVA"] + [f"MED_{n}" for n in NOTAS]
    print(f"  → {len(agg)} UFs | {len(df):,} participantes presentes")
    return agg


def analisar_correlacoes_uf(df_part_uf: pd.DataFrame,
                              df_res_uf: pd.DataFrame) -> pd.DataFrame:
    """
    Mescla os agregados por UF e calcula Spearman entre indicadores
    socioeconômicos e notas medianas.
    """
    df_uf = pd.merge(df_part_uf, df_res_uf, on="SG_UF_PROVA")
    print(f"  → {len(df_uf)} UFs com dados completos após merge")

    socioec_cols = ["Q007_mediana", "Q001_mediana", "Q002_mediana", "Q020_proporcao"]
    notas_uf     = [f"MED_{n}" for n in NOTAS]
    nomes_notas  = NOMES_NOTAS

    n_testes      = len(socioec_cols) * len(notas_uf)
    alpha_ajustado = bonferroni_alpha(ALPHA, n_testes)
    print(f"  Total de pares testados: {n_testes}")
    print(f"  Alpha ajustado (Bonferroni): {alpha_ajustado:.5f}")

    resultados = []
    for sc in socioec_cols:
        for nota_col, nota_nome in zip(notas_uf, nomes_notas):
            res = calcular_spearman(df_uf[sc], df_uf[nota_col])
            res["variavel_socioec"]  = sc.replace("_mediana", "").replace("_proporcao", "")
            res["label_socioec"]     = NOMES_SOCIOEC.get(
                sc.replace("_mediana", "_num").replace("_proporcao", "_num"), sc)
            res["nota"] = nota_nome
            res["sig_bonferroni"]  = res["p_valor"] < alpha_ajustado
            res["interpretacao"]   = interpretar_rho(res["rho"])
            resultados.append(res)

    df_res = pd.DataFrame(resultados)[[
        "label_socioec", "nota", "rho", "p_valor",
        "sig_bonferroni", "interpretacao", "n"
    ]]
    return df_res, df_uf, alpha_ajustado


def imprimir_resultados_uf(df_res: pd.DataFrame):
    """Imprime tabela de correlações UF-nível de forma organizada."""
    print("\n  Correlações de Spearman (nível UF, n=27):")
    print("  Rho > 0 → associação positiva (mais renda → nota mais alta por UF)")
    for var in df_res["label_socioec"].unique():
        sub = df_res[df_res["label_socioec"] == var][
            ["nota", "rho", "p_valor", "sig_bonferroni", "interpretacao"]
        ]
        print(f"\n  [{var}]")
        print(sub.round(4).to_string(index=False))


# ─── Principal ────────────────────────────────────────────────────────────────

def main():
    print("=" * 70)
    print("ENEM 2024 — Análise de Correlação de Spearman")
    print("=" * 70)

    # ── PARTE A ──────────────────────────────────────────────────────────────
    print("\n[PARTE A] Correlações entre notas (nível individual)")
    print("-" * 70)

    print("\n  Passo 1: Carregando notas (dataset completo em chunks)...")
    df_notas = carregar_notas_individual()

    print("\n  Passo 2: Calculando correlações de Spearman entre os 5 escores...")
    df_corr_notas, alpha_notas = analisar_correlacoes_notas(df_notas)
    imprimir_matriz_notas(df_corr_notas)

    print("\n  Tabela completa (ordenada por ρ):")
    print(df_corr_notas.round(4).to_string(index=False))

    # ── PARTE B ──────────────────────────────────────────────────────────────
    print("\n\n[PARTE B] Correlações socioeconômicas × notas (nível agregado por UF)")
    print("-" * 70)
    print("  NOTA: n=27 UFs — análise ecológica, não individual.")

    print("\n  Passo 3: Agregando PARTICIPANTES por UF...")
    df_part_uf = agregar_participantes_por_uf()

    print("\n  Passo 4: Agregando RESULTADOS por UF...")
    df_res_uf = agregar_resultados_por_uf()

    print("\n  Passo 5: Calculando correlações UF-nível...")
    df_corr_uf, df_uf_merged, alpha_uf = analisar_correlacoes_uf(df_part_uf, df_res_uf)
    imprimir_resultados_uf(df_corr_uf)

    # ── Salvar ───────────────────────────────────────────────────────────────
    df_corr_notas.to_csv(os.path.join(DIR_RES, "02_spearman_entre_notas.csv"), index=False)
    df_corr_uf.to_csv(os.path.join(DIR_RES, "02_spearman_socioec_x_notas_uf.csv"), index=False)
    df_uf_merged.to_csv(os.path.join(DIR_RES, "02_dados_agregados_uf.csv"), index=False)

    # ── Sumário das hipóteses ─────────────────────────────────────────────────
    print("\n" + "=" * 70)
    print("SUMÁRIO DAS HIPÓTESES")
    print("=" * 70)

    # H4: MT × CN
    h4 = df_corr_notas[
        ((df_corr_notas["var1"] == "MT") & (df_corr_notas["var2"] == "CN")) |
        ((df_corr_notas["var1"] == "CN") & (df_corr_notas["var2"] == "MT"))
    ].iloc[0]
    status_h4 = "CONFIRMADA" if h4["rho"] > 0.7 and h4["sig_bonferroni"] else "NÃO CONFIRMADA"
    print(f"H4 (MT×CN > 0,7): ρ={h4['rho']:.3f}, sig={h4['sig_bonferroni']} → {status_h4}")

    # H5: Redação vs. áreas objetivas
    red_pares = df_corr_notas[df_corr_notas["var1"] == "Redação"]
    if len(red_pares) == 0:
        red_pares = df_corr_notas[df_corr_notas["var2"] == "Redação"]
    rho_red_mean = red_pares["rho"].mean()
    rho_obj_mean = df_corr_notas[
        ~(df_corr_notas["var1"].isin(["Redação"]) | df_corr_notas["var2"].isin(["Redação"]))
    ]["rho"].mean()
    status_h5 = "CONFIRMADA" if rho_red_mean < rho_obj_mean else "NÃO CONFIRMADA"
    print(f"H5 (Redação < obj entre si): ρ_red={rho_red_mean:.3f}, ρ_obj={rho_obj_mean:.3f} → {status_h5}")

    # H1, H2, H3 (nível UF)
    for hip, var, nota_ref in [
        ("H1 (Renda → notas)", "Renda (Q007)", "CN"),
        ("H2 (Escol. mãe → notas)", "Escol. Mãe (Q002)", "CN"),
        ("H3 (Internet → notas)", "Internet (Q020)", "CN"),
    ]:
        sub = df_corr_uf[
            (df_corr_uf["label_socioec"] == var) &
            (df_corr_uf["nota"] == nota_ref)
        ]
        if len(sub):
            r = sub.iloc[0]
            status = "CONFIRMADA" if r["rho"] > 0 and r["sig_bonferroni"] else "NÃO CONFIRMADA (UF-nível)"
            print(f"{hip}: ρ={r['rho']:.3f}, p={r['p_valor']:.4f} → {status}")

    print(f"\n  Resultados salvos em: analise/resultados/")
    print("=" * 70)


if __name__ == "__main__":
    main()
