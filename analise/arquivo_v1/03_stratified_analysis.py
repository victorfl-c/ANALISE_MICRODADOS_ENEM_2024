"""
03_stratified_analysis.py
Análise Estratificada — ENEM 2024

Investiga H6: "A intensidade das correlações entre fatores socioeconômicos
e desempenho varia por região geográfica (UF)."

Estratégias aplicadas:
  1. Correlações entre notas por tipo de escola (TP_DEPENDENCIA_ADM_ESC)
     — dentro de RESULTADOS, nível individual.
  2. Médias e medianas de notas por UF (mapa de desempenho regional).
  3. Correlações UF-nível por REGIÃO (Norte/Nordeste vs Sul/Sudeste/CO)
     para verificar se a magnitude de ρ varia conforme a heterogeneidade
     socioeconômica regional.
  4. Distribuição de variáveis socioeconômicas por UF (PARTICIPANTES).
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

NOTAS      = ["NU_NOTA_CN", "NU_NOTA_CH", "NU_NOTA_LC", "NU_NOTA_MT", "NU_NOTA_REDACAO"]
NOMES_NOTAS = ["CN", "CH", "LC", "MT", "Redação"]

MAP_RENDA    = {c: i + 1 for i, c in enumerate("ABCDEFGHIJKLMNOPQ")}
MAP_ESCOL    = {"A": 1, "B": 2, "C": 3, "D": 4, "E": 5, "F": 6, "G": 7, "H": np.nan}
MAP_INTERNET = {"A": 0, "B": 1}

LABEL_ESCOLA = {1: "Federal", 2: "Estadual", 3: "Municipal", 4: "Privada"}

# Mapeamento UF → Região
REGIOES = {
    "AC": "Norte", "AM": "Norte", "AP": "Norte", "PA": "Norte",
    "RO": "Norte", "RR": "Norte", "TO": "Norte",
    "AL": "Nordeste", "BA": "Nordeste", "CE": "Nordeste", "MA": "Nordeste",
    "PB": "Nordeste", "PE": "Nordeste", "PI": "Nordeste", "RN": "Nordeste",
    "SE": "Nordeste",
    "DF": "Centro-Oeste", "GO": "Centro-Oeste", "MS": "Centro-Oeste",
    "MT": "Centro-Oeste",
    "ES": "Sudeste", "MG": "Sudeste", "RJ": "Sudeste", "SP": "Sudeste",
    "PR": "Sul", "RS": "Sul", "SC": "Sul",
}


def interpretar_rho(rho: float) -> str:
    v = abs(rho)
    if v < 0.20: return "Desprezível"
    elif v < 0.40: return "Fraca"
    elif v < 0.60: return "Moderada"
    elif v < 0.80: return "Forte"
    else: return "Muito forte"


def calcular_spearman_df(df: pd.DataFrame, col1: str, col2: str) -> dict:
    mask = df[col1].notna() & df[col2].notna()
    rho, p = stats.spearmanr(df.loc[mask, col1], df.loc[mask, col2])
    return {"rho": round(rho, 4), "p_valor": round(p, 6), "n": int(mask.sum())}


# ─── 1. Carregar RESULTADOS (dataset completo filtrado) ──────────────────────

def carregar_resultados_full():
    """Lê RESULTADOS completo em chunks; retorna apenas colunas necessárias."""
    print("  Lendo RESULTADOS (dataset completo)...")
    cols = [
        "SG_UF_PROVA", "TP_PRESENCA_CN", "TP_PRESENCA_CH",
        "TP_PRESENCA_LC", "TP_PRESENCA_MT", "TP_STATUS_REDACAO",
        "TP_DEPENDENCIA_ADM_ESC"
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
        chunks.append(chunk[mask][["SG_UF_PROVA", "TP_DEPENDENCIA_ADM_ESC"] + NOTAS])

    df = pd.concat(chunks, ignore_index=True)
    df["TIPO_ESCOLA"] = df["TP_DEPENDENCIA_ADM_ESC"].map(LABEL_ESCOLA)
    df["REGIAO"] = df["SG_UF_PROVA"].map(REGIOES)
    print(f"  → {len(df):,} registros filtrados")
    return df


# ─── 2. Correlações entre notas por tipo de escola ───────────────────────────

def correlacoes_por_escola(df: pd.DataFrame) -> pd.DataFrame:
    """
    Spearman entre cada par de notas, estratificado por tipo de escola.
    Escola com código de dependência administrativa: Federal, Estadual, Municipal, Privada.
    Participantes sem escola vinculada (NaN) = egressos de anos anteriores.
    """
    pares = list(combinations(range(len(NOTAS)), 2))
    resultados = []

    for escola in ["Federal", "Estadual", "Municipal", "Privada"]:
        sub = df[df["TIPO_ESCOLA"] == escola]
        if len(sub) < 30:
            continue
        for i, j in pares:
            r = calcular_spearman_df(sub, NOTAS[i], NOTAS[j])
            r["escola"] = escola
            r["par"] = f"{NOMES_NOTAS[i]}×{NOMES_NOTAS[j]}"
            r["interpretacao"] = interpretar_rho(r["rho"])
            resultados.append(r)

    df_res = pd.DataFrame(resultados)[
        ["escola", "par", "rho", "p_valor", "n", "interpretacao"]
    ]
    return df_res


# ─── 3. Médias e medianas de notas por UF ─────────────────────────────────────

def notas_por_uf(df: pd.DataFrame) -> pd.DataFrame:
    """Calcula estatísticas descritivas das notas por UF e adiciona região."""
    agg_media  = df.groupby("SG_UF_PROVA")[NOTAS].mean().round(2)
    agg_median = df.groupby("SG_UF_PROVA")[NOTAS].median().round(2)
    agg_n      = df.groupby("SG_UF_PROVA")[NOTAS[0]].count().rename("n_presentes")

    agg_media.columns  = [f"MEDIA_{c}" for c in NOTAS]
    agg_median.columns = [f"MED_{c}" for c in NOTAS]

    df_uf = pd.concat([agg_media, agg_median, agg_n], axis=1).reset_index()
    df_uf["REGIAO"] = df_uf["SG_UF_PROVA"].map(REGIOES)
    df_uf = df_uf.sort_values("MEDIA_NU_NOTA_MT", ascending=False)
    return df_uf


# ─── 4. Correlação UF-nível estratificada por região ──────────────────────────

def carregar_participantes_uf():
    """Agrega PARTICIPANTES por UF para variáveis socioeconômicas."""
    print("  Lendo PARTICIPANTES em chunks...")
    cols = ["SG_UF_PROVA", "Q001", "Q002", "Q007", "Q020"]
    acumulador = []
    for chunk in pd.read_csv(PARTICIPANTES, usecols=cols,
                             chunksize=CHUNKSIZE, **LEITURA_KWARGS):
        chunk["Q001_num"] = chunk["Q001"].map(MAP_ESCOL)
        chunk["Q002_num"] = chunk["Q002"].map(MAP_ESCOL)
        chunk["Q007_num"] = chunk["Q007"].map(MAP_RENDA)
        chunk["Q020_num"] = chunk["Q020"].map(MAP_INTERNET)
        acumulador.append(chunk[["SG_UF_PROVA", "Q001_num", "Q002_num",
                                  "Q007_num", "Q020_num"]])
    df = pd.concat(acumulador, ignore_index=True)
    agg = df.groupby("SG_UF_PROVA").agg(
        Q007_med=("Q007_num", "median"),
        Q001_med=("Q001_num", "median"),
        Q002_med=("Q002_num", "median"),
        Q020_prop=("Q020_num", "mean"),
    ).reset_index()
    agg["REGIAO"] = agg["SG_UF_PROVA"].map(REGIOES)
    return agg


def correlacoes_uf_por_regiao(df_uf_merged: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula Spearman (Q007×CN) por grupo de região para testar H6.
    Usa o dataset UF com dados socioeconômicos e notas já mesclados.
    """
    regioes_grupos = {
        "Norte+Nordeste": ["Norte", "Nordeste"],
        "Sul+Sudeste+CO": ["Sul", "Sudeste", "Centro-Oeste"],
        "Todas as regiões": list(REGIOES.values()),
    }
    pares_teste = [
        ("Q007_med",  "MED_NU_NOTA_CN",  "Renda × CN"),
        ("Q020_prop", "MED_NU_NOTA_CN",  "Internet × CN"),
        ("Q001_med",  "MED_NU_NOTA_CN",  "Escol.Pai × CN"),
    ]
    resultados = []
    for grupo_nome, regioes in regioes_grupos.items():
        sub = df_uf_merged[df_uf_merged["REGIAO"].isin(regioes)]
        for col1, col2, label in pares_teste:
            if len(sub) < 5:
                continue
            r = calcular_spearman_df(sub, col1, col2)
            r["grupo"] = grupo_nome
            r["par"] = label
            r["interpretacao"] = interpretar_rho(r["rho"])
            resultados.append(r)

    df_res = pd.DataFrame(resultados)[
        ["grupo", "par", "rho", "p_valor", "n", "interpretacao"]
    ]
    return df_res


# ─── 5. Distribuição de renda por UF (PARTICIPANTES) ─────────────────────────

def renda_por_uf(df_part_uf: pd.DataFrame) -> pd.DataFrame:
    """Tabela de renda mediana e proporção com internet por UF e região."""
    df = df_part_uf.copy()
    df["REGIAO"] = df["SG_UF_PROVA"].map(REGIOES)
    df = df.sort_values("Q007_med", ascending=False)
    return df


# ─── Principal ────────────────────────────────────────────────────────────────

def main():
    print("=" * 70)
    print("ENEM 2024 — Análise Estratificada")
    print("=" * 70)

    print("\n[1/5] Carregando RESULTADOS completo (filtrado)...")
    df_res = carregar_resultados_full()

    print("\n[2/5] Correlações entre notas por tipo de escola...")
    df_corr_escola = correlacoes_por_escola(df_res)
    print("\n  Correlações por tipo de escola (Spearman ρ):")

    # Tabela pivô para leitura mais fácil
    pivot = df_corr_escola.pivot_table(
        index="par", columns="escola", values="rho"
    ).round(3)
    print(pivot.to_string())

    print("\n[3/5] Estatísticas de notas por UF...")
    df_uf = notas_por_uf(df_res)
    print("\n  Ranking UFs por nota média de Matemática (top 10 e bottom 10):")
    cols_show = ["SG_UF_PROVA", "REGIAO", "MEDIA_NU_NOTA_MT",
                 "MEDIA_NU_NOTA_CN", "MEDIA_NU_NOTA_REDACAO", "n_presentes"]
    print("  -- Top 10 --")
    print(df_uf.head(10)[cols_show].to_string(index=False))
    print("  -- Bottom 10 --")
    print(df_uf.tail(10)[cols_show].to_string(index=False))

    print("\n[4/5] Carregando indicadores socioeconômicos por UF...")
    df_part_uf = carregar_participantes_uf()
    print("\n  Renda e internet por UF (ranking decrescente de renda mediana):")
    df_renda_uf = renda_por_uf(df_part_uf)
    print(df_renda_uf[["SG_UF_PROVA", "REGIAO", "Q007_med",
                         "Q020_prop", "Q001_med"]].to_string(index=False))

    # Merge UF-nível para análise regional
    df_uf_merged = pd.merge(
        df_part_uf,
        df_uf[["SG_UF_PROVA"] + [c for c in df_uf.columns if c.startswith("MED_")]],
        on="SG_UF_PROVA"
    )
    df_uf_merged["REGIAO"] = df_uf_merged["SG_UF_PROVA"].map(REGIOES)

    print("\n[5/5] Correlações UF-nível por grupo de região (teste H6)...")
    df_corr_regiao = correlacoes_uf_por_regiao(df_uf_merged)
    print("\n  H6: Intensidade das correlações varia por região?")
    print(df_corr_regiao.to_string(index=False))

    # ── Salvar ────────────────────────────────────────────────────────────────
    df_corr_escola.to_csv(
        os.path.join(DIR_RES, "03_spearman_por_tipo_escola.csv"), index=False)
    df_uf.to_csv(
        os.path.join(DIR_RES, "03_notas_por_uf.csv"), index=False)
    df_renda_uf.to_csv(
        os.path.join(DIR_RES, "03_socioec_por_uf.csv"), index=False)
    df_corr_regiao.to_csv(
        os.path.join(DIR_RES, "03_spearman_por_regiao.csv"), index=False)
    df_uf_merged.to_csv(
        os.path.join(DIR_RES, "03_dados_uf_merged.csv"), index=False)

    print("\n" + "=" * 70)
    print("ACHADOS PRINCIPAIS:")

    # Diferença privada vs estadual
    priv = df_corr_escola[df_corr_escola["escola"] == "Privada"][["par", "rho"]].set_index("par")
    est  = df_corr_escola[df_corr_escola["escola"] == "Estadual"][["par", "rho"]].set_index("par")
    if not priv.empty and not est.empty:
        diff = (priv["rho"] - est["rho"]).dropna()
        print(f"  • Privada vs Estadual: diff média de ρ = {diff.mean():.3f}")

    # Região com maiores diferenças
    norte_renda = df_corr_regiao[
        (df_corr_regiao["grupo"] == "Norte+Nordeste") &
        (df_corr_regiao["par"] == "Renda × CN")
    ]
    sul_renda = df_corr_regiao[
        (df_corr_regiao["grupo"] == "Sul+Sudeste+CO") &
        (df_corr_regiao["par"] == "Renda × CN")
    ]
    if not norte_renda.empty and not sul_renda.empty:
        print(f"  • H6: Renda×CN: Norte/NE ρ={norte_renda['rho'].values[0]:.3f}"
              f"  vs Sul/SE/CO ρ={sul_renda['rho'].values[0]:.3f}")

    top_uf = df_uf.iloc[0]
    bot_uf = df_uf.iloc[-1]
    print(f"  • UF com maior nota MT: {top_uf['SG_UF_PROVA']} ({top_uf['MEDIA_NU_NOTA_MT']:.1f})")
    print(f"  • UF com menor nota MT: {bot_uf['SG_UF_PROVA']} ({bot_uf['MEDIA_NU_NOTA_MT']:.1f})")

    print(f"\n  Resultados salvos em: analise/resultados/")
    print("=" * 70)


if __name__ == "__main__":
    main()
