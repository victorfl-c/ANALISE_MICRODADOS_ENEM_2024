"""
01_exploratory.py
Análise Exploratória dos Microdados do ENEM 2024

IMPORTANTE — Restrição LGPD:
Os arquivos PARTICIPANTES_2024.csv e RESULTADOS_2024.csv NÃO possuem chave de
ligação em comum (decisão intencional do INEP para proteger a privacidade dos
participantes, conforme a LGPD). Por isso:
  - Correlações individuais entre variáveis socioeconômicas e notas são impossíveis.
  - A análise socioeconômica × notas será feita no nível AGREGADO por UF (n=27).
  - Correlações entre notas são feitas no nível individual (dentro de RESULTADOS).

Mapeamento das variáveis socioeconômicas (2024, diferente de edições anteriores):
  Q001 = Escolaridade do pai (A–G ordinal; H = Não sei)
  Q002 = Escolaridade da mãe (A–G ordinal; H = Não sei)
  Q006 = Você possui renda? (A=Não; B=Sim) — binária
  Q007 = Renda mensal familiar (A=Nenhuma → Q=Acima de R$28.240) — RENDA ORDINAL
  Q020 = Acesso à internet por wi-fi em casa (A=Não; B=Sim) — binária
  Q023 = Tipo de escola do Ensino Médio (A=Pública → E=Privada) — ordinal
"""

import os
import sys
import pandas as pd
import numpy as np

# Força UTF-8 no stdout para evitar erros de encoding no Windows
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ─── Caminhos ────────────────────────────────────────────────────────────────
BASE = os.path.join(os.path.dirname(__file__), "..")
PARTICIPANTES = os.path.join(BASE, "DADOS", "PARTICIPANTES_2024.csv")
RESULTADOS    = os.path.join(BASE, "DADOS", "RESULTADOS_2024.csv")
DIR_RES       = os.path.join(os.path.dirname(__file__), "resultados")
os.makedirs(DIR_RES, exist_ok=True)

LEITURA_KWARGS = dict(sep=";", encoding="latin-1", low_memory=False)
NROWS_AMOSTRA  = 100_000   # amostra inicial para EDA

# ─── Mapeamentos ordinais ─────────────────────────────────────────────────────
# Q001 / Q002 – Escolaridade (A=1 = nunca estudou … G=7 = pós-graduação; H→NaN)
MAP_ESCOLARIDADE = {"A": 1, "B": 2, "C": 3, "D": 4, "E": 5, "F": 6, "G": 7, "H": np.nan}

# Q007 – Renda familiar mensal (A=1=sem renda … Q=17=acima de R$28.240)
MAP_RENDA = {c: i + 1 for i, c in enumerate("ABCDEFGHIJKLMNOPQ")}

# Q020 – Acesso à internet (A=0=Não; B=1=Sim)
MAP_INTERNET = {"A": 0, "B": 1}

# Q023 – Tipo de escola EM (A=1=só pública … E=5=só privada com bolsa; F→NaN)
MAP_ESCOLA_Q023 = {"A": 1, "B": 2, "C": 3, "D": 4, "E": 5, "F": np.nan}

# TP_DEPENDENCIA_ADM_ESC (RESULTADOS) – 1=Federal 2=Estadual 3=Municipal 4=Privada
LABEL_DEP_ESC = {1: "Federal", 2: "Estadual", 3: "Municipal", 4: "Privada"}


def carregar_participantes(nrows=None):
    """Carrega PARTICIPANTES com colunas de interesse e converte ordinais."""
    print(f"  Lendo PARTICIPANTES_2024.csv (nrows={nrows or 'todos'})...")
    cols = ["SG_UF_PROVA", "TP_SEXO", "TP_COR_RACA", "TP_FAIXA_ETARIA",
            "Q001", "Q002", "Q006", "Q007", "Q020", "Q023"]
    df = pd.read_csv(PARTICIPANTES, usecols=cols, nrows=nrows, **LEITURA_KWARGS)

    # Conversões ordinais
    df["Q001_num"] = df["Q001"].map(MAP_ESCOLARIDADE)
    df["Q002_num"] = df["Q002"].map(MAP_ESCOLARIDADE)
    df["Q007_num"] = df["Q007"].map(MAP_RENDA)
    df["Q020_num"] = df["Q020"].map(MAP_INTERNET)
    df["Q023_num"] = df["Q023"].map(MAP_ESCOLA_Q023)

    print(f"  → {len(df):,} registros carregados.")
    return df


def carregar_resultados(nrows=None):
    """Carrega RESULTADOS filtrando presentes em todas as provas e redação não anulada."""
    print(f"  Lendo RESULTADOS_2024.csv (nrows={nrows or 'todos'})...")
    cols = ["SG_UF_PROVA", "TP_PRESENCA_CN", "TP_PRESENCA_CH",
            "TP_PRESENCA_LC", "TP_PRESENCA_MT", "TP_STATUS_REDACAO",
            "NU_NOTA_CN", "NU_NOTA_CH", "NU_NOTA_LC", "NU_NOTA_MT",
            "NU_NOTA_REDACAO", "TP_DEPENDENCIA_ADM_ESC"]
    df = pd.read_csv(RESULTADOS, usecols=cols, nrows=nrows, **LEITURA_KWARGS)

    # Filtro: presença em todos os dias + redação não anulada (status 6 = anulada)
    mascara = (
        (df["TP_PRESENCA_CN"] == 1) &
        (df["TP_PRESENCA_CH"] == 1) &
        (df["TP_PRESENCA_LC"] == 1) &
        (df["TP_PRESENCA_MT"] == 1) &
        (df["TP_STATUS_REDACAO"] != 6)
    )
    df = df[mascara].copy()
    df["TIPO_ESCOLA"] = df["TP_DEPENDENCIA_ADM_ESC"].map(LABEL_DEP_ESC)
    print(f"  → {len(df):,} registros após filtro de presença e redação.")
    return df


def descrever_participantes(df):
    """Tabelas descritivas das variáveis socioeconômicas."""
    print("\n── Distribuições socioeconômicas (PARTICIPANTES) ──")

    # Renda familiar (Q007)
    renda_counts = df["Q007"].value_counts(dropna=False).sort_index()
    renda_pct    = (renda_counts / len(df) * 100).round(2)
    label_renda  = {
        "A": "Nenhuma", "B": "Até R$1.412", "C": "R$1.412–2.118",
        "D": "R$2.118–2.824", "E": "R$2.824–3.530", "F": "R$3.530–4.236",
        "G": "R$4.236–5.648", "H": "R$5.648–7.060", "I": "R$7.060–8.472",
        "J": "R$8.472–9.884", "K": "R$9.884–11.296", "L": "R$11.296–12.708",
        "M": "R$12.708–14.120", "N": "R$14.120–16.944", "O": "R$16.944–21.180",
        "P": "R$21.180–28.240", "Q": "Acima de R$28.240",
    }
    tab_renda = pd.DataFrame({"contagem": renda_counts, "pct": renda_pct})
    tab_renda.index = [label_renda.get(str(i), str(i)) for i in tab_renda.index]
    print("\nRenda familiar (Q007):")
    print(tab_renda.to_string())

    # Escolaridade do pai e da mãe (Q001/Q002)
    label_escol = {
        "A": "Nunca estudou", "B": "Fund. incompleto (5° ano)",
        "C": "Fund. incompleto (9° ano)", "D": "Fundamental completo",
        "E": "Médio completo", "F": "Superior completo", "G": "Pós-graduação",
        "H": "Não sei",
    }
    for var, nome in [("Q001", "Escolaridade do pai"), ("Q002", "Escolaridade da mãe")]:
        cnt = df[var].value_counts(dropna=False).sort_index()
        tab = pd.DataFrame({
            "contagem": cnt,
            "pct": (cnt / len(df) * 100).round(2)
        })
        tab.index = [label_escol.get(str(i), str(i)) for i in tab.index]
        print(f"\n{nome} ({var}):")
        print(tab.to_string())

    # Internet (Q020)
    cnt_int = df["Q020"].value_counts(dropna=False)
    print(f"\nAcesso à internet em casa (Q020):")
    print(f"  Não (A): {cnt_int.get('A', 0):,}  ({cnt_int.get('A', 0)/len(df)*100:.1f}%)")
    print(f"  Sim (B): {cnt_int.get('B', 0):,}  ({cnt_int.get('B', 0)/len(df)*100:.1f}%)")

    # Tipo de escola (Q023)
    label_esc = {
        "A": "Só pública", "B": "Parte pública/privada s/ bolsa",
        "C": "Parte pública/privada c/ bolsa", "D": "Só privada s/ bolsa",
        "E": "Só privada c/ bolsa", "F": "Não frequentei",
    }
    cnt_esc = df["Q023"].value_counts(dropna=False).sort_index()
    tab_esc = pd.DataFrame({
        "contagem": cnt_esc,
        "pct": (cnt_esc / len(df) * 100).round(2)
    })
    tab_esc.index = [label_esc.get(str(i), str(i)) for i in tab_esc.index]
    print(f"\nTipo de escola EM (Q023):")
    print(tab_esc.to_string())

    # Sexo e raça
    label_raca = {0: "Não declarado", 1: "Branca", 2: "Preta",
                  3: "Parda", 4: "Amarela", 5: "Indígena", 6: "N/D"}
    print(f"\nSexo:")
    print(df["TP_SEXO"].value_counts(dropna=False).to_string())
    print(f"\nRaça/cor:")
    cnt_raca = df["TP_COR_RACA"].value_counts(dropna=False)
    cnt_raca.index = [label_raca.get(i, i) for i in cnt_raca.index]
    print(cnt_raca.to_string())

    return tab_renda, tab_esc


def descrever_resultados(df):
    """Estatísticas descritivas das notas e distribuição por tipo de escola."""
    print("\n── Notas (RESULTADOS, apenas presentes) ──")
    notas = ["NU_NOTA_CN", "NU_NOTA_CH", "NU_NOTA_LC", "NU_NOTA_MT", "NU_NOTA_REDACAO"]
    stats = df[notas].describe(percentiles=[0.25, 0.5, 0.75]).T
    stats.columns = ["n", "média", "dp", "mín", "Q1", "mediana", "Q3", "máx"]
    print(stats.round(2).to_string())

    print("\n── Tipo de escola (RESULTADOS, TP_DEPENDENCIA_ADM_ESC) ──")
    cnt = df["TIPO_ESCOLA"].value_counts(dropna=False)
    tab = pd.DataFrame({"contagem": cnt, "pct": (cnt / len(df) * 100).round(2)})
    print(tab.to_string())

    print("\n── Nota média por tipo de escola ──")
    media_escola = df.groupby("TIPO_ESCOLA")[notas].mean().round(2)
    print(media_escola.to_string())

    return stats, media_escola


def salvar_resultados(tab_renda, tab_esc, stats_notas, media_escola, df_part, df_res):
    """Salva tabelas intermediárias como CSV."""
    tab_renda.to_csv(os.path.join(DIR_RES, "01_distribuicao_renda_q007.csv"))
    tab_esc.to_csv(os.path.join(DIR_RES, "01_distribuicao_escola_q023.csv"))
    stats_notas.to_csv(os.path.join(DIR_RES, "01_estatisticas_notas.csv"))
    media_escola.to_csv(os.path.join(DIR_RES, "01_media_notas_por_escola.csv"))

    # Aggregado por UF — usado nas etapas seguintes
    agg_part = df_part.groupby("SG_UF_PROVA").agg(
        Q001_mediana=("Q001_num", "median"),
        Q002_mediana=("Q002_num", "median"),
        Q007_mediana=("Q007_num", "median"),
        Q020_proporcao=("Q020_num", "mean"),
        Q023_mediana=("Q023_num", "median"),
        n_participantes=("Q007_num", "count"),
    ).reset_index()

    notas = ["NU_NOTA_CN", "NU_NOTA_CH", "NU_NOTA_LC", "NU_NOTA_MT", "NU_NOTA_REDACAO"]
    agg_res = df_res.groupby("SG_UF_PROVA")[notas].median().reset_index()
    agg_res.columns = ["SG_UF_PROVA"] + [c.replace("NU_", "MED_") for c in notas]

    agg_part.to_csv(os.path.join(DIR_RES, "01_agregado_uf_participantes.csv"), index=False)
    agg_res.to_csv(os.path.join(DIR_RES, "01_agregado_uf_resultados.csv"), index=False)
    print(f"\n  Resultados salvos em: analise/resultados/")


def main():
    print("=" * 60)
    print("ENEM 2024 — Análise Exploratória")
    print(f"ATENÇÃO: usando amostra de {NROWS_AMOSTRA:,} registros")
    print("=" * 60)

    print("\n[1/4] Carregando dados (amostra)...")
    df_part = carregar_participantes(nrows=NROWS_AMOSTRA)
    df_res  = carregar_resultados(nrows=NROWS_AMOSTRA)

    print("\n[2/4] Descrevendo variáveis socioeconômicas (PARTICIPANTES)...")
    tab_renda, tab_esc = descrever_participantes(df_part)

    print("\n[3/4] Descrevendo notas (RESULTADOS)...")
    stats_notas, media_escola = descrever_resultados(df_res)

    print("\n[4/4] Salvando resultados intermediários...")
    salvar_resultados(tab_renda, tab_esc, stats_notas, media_escola, df_part, df_res)

    print("\n" + "=" * 60)
    print("ACHADOS PRINCIPAIS:")
    print("  • Ambos os arquivos têm ~4,3 M de registros.")
    print("  • PARTICIPANTES e RESULTADOS NÃO têm chave de ligação (LGPD).")
    print("  • Renda (Q007), escolaridade (Q001/Q002) e internet (Q020) estão")
    print("    apenas em PARTICIPANTES; notas apenas em RESULTADOS.")
    print("  • Análise socioeconômica × notas será feita no nível agregado por UF.")
    print("  • Correlações entre notas serão feitas ao nível individual.")
    print("=" * 60)


if __name__ == "__main__":
    main()
