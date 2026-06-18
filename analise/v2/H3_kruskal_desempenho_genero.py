"""
H3 — Kruskal-Wallis / Mann-Whitney: Desempenho por sexo (concluintes do EM)
Nível de análise: UF-nível (restrição LGPD — sem join individual).

Filtro PARTICIPANTES: TP_ST_CONCLUSAO in [1, 2]
  - 1 = "Já concluí o Ensino Médio"  (SAS label confirmado)
  - 2 = "Estou cursando e concluirei o EM em 2024"
  Nota: a spec mencionou TP_ST_CONCLUSAO == 2 como "concluiu"; o SAS confirma
  que 2 = cursando. Usamos [1, 2] para cobrir concluintes e formandos de 2024.

H0: a distribuição do desempenho geral é igual entre os sexos.
H1: as distribuições diferem entre M e F.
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

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ─── Caminhos ────────────────────────────────────────────────────────────────
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RESULTADOS_CSV    = os.path.join(ROOT, "DADOS", "RESULTADOS_2024.csv")
PARTICIPANTES_CSV = os.path.join(ROOT, "DADOS", "PARTICIPANTES_2024.csv")
DIR_CSV = os.path.join(ROOT, "analise", "v2", "resultados")
DIR_PNG = os.path.join(ROOT, "analise", "v2", "graficos")
os.makedirs(DIR_CSV, exist_ok=True)
os.makedirs(DIR_PNG, exist_ok=True)

CHUNKSIZE = 50_000
LEITURA_KWARGS = dict(sep=";", encoding="latin-1", low_memory=False)

NOTAS = ["NU_NOTA_CN","NU_NOTA_CH","NU_NOTA_LC","NU_NOTA_MT","NU_NOTA_REDACAO"]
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

# ─── 1. Carregar PARTICIPANTES — distribuição por sexo e faixa etária ─────────
print("Carregando PARTICIPANTES (TP_ST_CONCLUSAO, TP_SEXO, TP_FAIXA_ETARIA)...")
cols_par = ["SG_UF_PROVA","TP_SEXO","TP_FAIXA_ETARIA","TP_ST_CONCLUSAO"]

# Acumuladores UF × sexo
uf_sexo_count = {}   # {(uf, sexo): contagem}
uf_sexo_etaria = {}  # {(uf, sexo): [faixas etárias]}
dist_sexo_global = {"M": 0, "F": 0}
dist_etaria_sexo = {}   # {(faixa, sexo): contagem}
n_par = 0

for chunk in pd.read_csv(PARTICIPANTES_CSV, chunksize=CHUNKSIZE,
                         usecols=cols_par, **LEITURA_KWARGS):
    # Filtro: concluintes e cursando EM em 2024
    f = chunk[chunk["TP_ST_CONCLUSAO"].isin([1, 2])].copy()
    f = f.dropna(subset=["TP_SEXO", "SG_UF_PROVA"])
    n_par += len(f)

    for (uf, sexo), grp in f.groupby(["SG_UF_PROVA", "TP_SEXO"]):
        uf_sexo_count[(uf, sexo)] = uf_sexo_count.get((uf, sexo), 0) + len(grp)
        if sexo in ("M", "F"):
            dist_sexo_global[sexo] = dist_sexo_global.get(sexo, 0) + len(grp)

    # Distribuição faixa etária × sexo
    f2 = f.dropna(subset=["TP_FAIXA_ETARIA"])
    for (faixa, sexo), grp in f2.groupby(["TP_FAIXA_ETARIA", "TP_SEXO"]):
        dist_etaria_sexo[(faixa, sexo)] = dist_etaria_sexo.get((faixa, sexo), 0) + len(grp)

    print(f"  {n_par:,} concluintes processados...", end="\r")

print(f"\n  Total concluintes/cursando EM: {n_par:,}")
print(f"  F: {dist_sexo_global.get('F', 0):,}  |  M: {dist_sexo_global.get('M', 0):,}")

# Proporção feminina por UF
ufs_all = sorted({k[0] for k in uf_sexo_count.keys()})
prop_f_uf = {}
for uf in ufs_all:
    nF = uf_sexo_count.get((uf, "F"), 0)
    nM = uf_sexo_count.get((uf, "M"), 0)
    total = nF + nM
    prop_f_uf[uf] = nF / total if total > 0 else np.nan

prop_df = pd.DataFrame([
    {"SG_UF_PROVA": uf,
     "n_F": uf_sexo_count.get((uf, "F"), 0),
     "n_M": uf_sexo_count.get((uf, "M"), 0),
     "prop_F": prop_f_uf[uf],
     "REGIAO": REGIOES.get(uf, "?")}
    for uf in ufs_all
])
prop_df["sexo_dominante"] = prop_df["prop_F"].apply(lambda x: "F" if x >= 0.5 else "M")

print("\n--- Proporção feminina por UF (concluintes EM) ---")
print(prop_df[["SG_UF_PROVA","REGIAO","n_F","n_M","prop_F","sexo_dominante"]]
      .sort_values("prop_F", ascending=False).to_string(index=False))

# ─── 2. Carregar RESULTADOS — nota geral por UF ───────────────────────────────
print("\nCarregando RESULTADOS (nota geral por UF)...")
cols_res = ["SG_UF_PROVA","TP_PRESENCA_CN","TP_PRESENCA_CH","TP_PRESENCA_LC",
            "TP_PRESENCA_MT","TP_STATUS_REDACAO"] + NOTAS

nota_acum = {}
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
        nota_acum.setdefault(uf, []).extend(grp["NOTA_GERAL"].tolist())
    print(f"  {n_res:,} registros processados...", end="\r")

print()
nota_uf = pd.DataFrame(
    {uf: {"nota_geral_mediana": np.median(vals)}
     for uf, vals in nota_acum.items()}
).T.reset_index().rename(columns={"index": "SG_UF_PROVA"})
nota_uf["nota_geral_mediana"] = nota_uf["nota_geral_mediana"].astype(float)

# ─── 3. Merge UF-nível ───────────────────────────────────────────────────────
print("\nMerging dados UF-nível...")
df_uf = prop_df.merge(nota_uf, on="SG_UF_PROVA").dropna(subset=["nota_geral_mediana"])
print(f"n UFs no merge: {len(df_uf)}")

# ─── 4. Mann-Whitney: UFs com maioria F vs maioria M ─────────────────────────
print("\nCalculando Mann-Whitney U (nota_geral: UFs dominadas por F vs M)...")
grupo_F = df_uf[df_uf["sexo_dominante"] == "F"]["nota_geral_mediana"].values
grupo_M = df_uf[df_uf["sexo_dominante"] == "M"]["nota_geral_mediana"].values

print(f"  UFs dominadas por F: {len(grupo_F)}  |  por M: {len(grupo_M)}")

if len(grupo_F) >= 2 and len(grupo_M) >= 2:
    U_stat, p_mw = stats.mannwhitneyu(grupo_F, grupo_M, alternative="two-sided")
    rejeita = p_mw < 0.05
    print(f"  U = {U_stat:.2f}  |  p = {p_mw:.4e}")
    print(f"  Decisão: {'REJEITA H0' if rejeita else 'NÃO rejeita H0'} (α=0,05)")
    med_F = np.median(grupo_F)
    med_M = np.median(grupo_M)
    print(f"  Mediana nota_geral (UFs maioria F): {med_F:.2f}")
    print(f"  Mediana nota_geral (UFs maioria M): {med_M:.2f}")
else:
    U_stat, p_mw, rejeita = np.nan, np.nan, None
    print("  AVISO: grupos insuficientes para Mann-Whitney — todos UFs com maioria F.")
    print("  Usando Spearman(prop_F, nota_geral) como alternativa...")

# Bônus: Spearman prop_F × nota_geral
rho_bonus, p_bonus = stats.spearmanr(df_uf["prop_F"], df_uf["nota_geral_mediana"])
print(f"\n  Bônus — Spearman(prop_F × nota_geral): ρ={rho_bonus:.3f}  p={p_bonus:.4e}")

# ─── 5. Distribuição faixa etária × sexo ─────────────────────────────────────
print("\n--- Faixa etária por sexo (concluintes EM) ---")
etaria_items = [(f, s, c) for (f, s), c in dist_etaria_sexo.items()
                if s in ("M", "F")]
etaria_df = pd.DataFrame(etaria_items, columns=["FAIXA", "SEXO", "COUNT"])
etaria_piv = etaria_df.pivot_table(index="FAIXA", columns="SEXO",
                                    values="COUNT", fill_value=0)
etaria_piv["TOTAL"] = etaria_piv.sum(axis=1)
etaria_piv = etaria_piv.sort_index()
print(etaria_piv.to_string())

# ─── 6. Salvar CSVs ──────────────────────────────────────────────────────────
print("\nSalvando resultados...")
df_uf.to_csv(os.path.join(DIR_CSV, "H3_dados_uf.csv"), index=False)
etaria_piv.reset_index().to_csv(os.path.join(DIR_CSV, "H3_faixa_etaria_por_sexo.csv"))
pd.DataFrame({
    "U_estatistica": [U_stat], "p_valor_mannwhitney": [p_mw],
    "rejeita_H0": [rejeita],
    "rho_spearman_propF_nota": [rho_bonus],
    "p_spearman_bonus": [p_bonus],
    "n_ufs_maioria_F": [len(grupo_F)],
    "n_ufs_maioria_M": [len(grupo_M)],
}).to_csv(os.path.join(DIR_CSV, "H3_kruskal_desempenho_genero.csv"), index=False)

# ─── 7. Gráfico 1 — Boxplot: nota_geral por sexo dominante na UF ─────────────
print("\nGerando gráficos...")
fig, ax = plt.subplots(figsize=(7, 5))
grupos_box = {"F (maioria feminina)": grupo_F, "M (maioria masculina)": grupo_M}
labels_box = [k for k, v in grupos_box.items() if len(v) > 0]
dados_box  = [v for v in grupos_box.values() if len(v) > 0]
cores_box  = ["#E91E63", "#1976D2"][:len(labels_box)]

bp = ax.boxplot(dados_box, patch_artist=True,
                medianprops=dict(color="black", linewidth=2))
for patch, cor in zip(bp["boxes"], cores_box):
    patch.set_facecolor(cor)
    patch.set_alpha(0.75)

# Pontos individuais (apenas 27 UFs)
for i, (g, cor) in enumerate(zip(dados_box, cores_box), 1):
    jitter = np.random.default_rng(0).uniform(-0.12, 0.12, len(g))
    ax.scatter(np.full(len(g), i) + jitter, g, color=cor,
               alpha=0.8, zorder=4, s=55, edgecolors="white", linewidth=0.5)

ax.set_xticklabels(labels_box, fontsize=11)
ax.set_ylabel("Nota geral mediana por UF", fontsize=11)
ax.set_title(
    "Nota Geral por Sexo Dominante na UF (ENEM 2024)\n"
    f"Mann-Whitney U={U_stat:.1f}, p={p_mw:.4f}" if not np.isnan(U_stat)
    else "Nota Geral por Sexo Dominante na UF (ENEM 2024)\n(grupos insuficientes para Mann-Whitney)",
    fontsize=11
)
ax.grid(axis="y", alpha=0.3, linestyle="--")
ax.text(0.02, 0.01,
        "UF-nível (n=27). Não equivale à comparação individual.",
        transform=ax.transAxes, fontsize=8, color="gray")
plt.tight_layout()
p1 = os.path.join(DIR_PNG, "H3_boxplot_nota_por_sexo_dominante.png")
plt.savefig(p1, dpi=150)
plt.close()
print(f"  Salvo: {p1}")

# ─── 8. Gráfico 2 — Bar chart: proporção por sexo × faixa etária ─────────────
if "F" in etaria_piv.columns and "M" in etaria_piv.columns:
    fig, ax = plt.subplots(figsize=(12, 5))
    faixas = etaria_piv.index.tolist()
    x = np.arange(len(faixas))
    total_por_faixa = etaria_piv[["F", "M"]].sum(axis=1)
    pct_F = (etaria_piv["F"] / total_por_faixa * 100).values
    pct_M = (etaria_piv["M"] / total_por_faixa * 100).values

    ax.bar(x - 0.2, pct_F, 0.4, label="Feminino", color="#E91E63", alpha=0.8)
    ax.bar(x + 0.2, pct_M, 0.4, label="Masculino", color="#1976D2", alpha=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels([f"Faixa {f}" for f in faixas], rotation=45, ha="right", fontsize=9)
    ax.set_ylabel("% por sexo dentro da faixa etária", fontsize=11)
    ax.set_title(
        "Proporção de Concluintes/Cursando EM por Sexo e Faixa Etária (ENEM 2024)\n"
        "(TP_ST_CONCLUSAO in [1, 2])",
        fontsize=11
    )
    ax.legend(fontsize=10)
    ax.grid(axis="y", alpha=0.3, linestyle="--")
    ax.set_ylim(0, 100)
    plt.tight_layout()
    p2 = os.path.join(DIR_PNG, "H3_barchart_sexo_por_faixa_etaria.png")
    plt.savefig(p2, dpi=150)
    plt.close()
    print(f"  Salvo: {p2}")

# ─── 9. Gráfico 3 — Scatter: prop_F × nota_geral (UF-nível) ──────────────────
fig, ax = plt.subplots(figsize=(11, 7))
for _, row in df_uf.iterrows():
    cor = CORES_REGIAO.get(row["REGIAO"], "gray")
    ax.scatter(row["prop_F"], row["nota_geral_mediana"],
               color=cor, s=90, zorder=3, edgecolors="white", linewidth=0.6)
    ax.annotate(row["SG_UF_PROVA"],
                (row["prop_F"], row["nota_geral_mediana"]),
                xytext=(4, 3), textcoords="offset points", fontsize=8)

# Linha de tendência
coef = np.polyfit(df_uf["prop_F"], df_uf["nota_geral_mediana"], 1)
x_l = np.linspace(df_uf["prop_F"].min(), df_uf["prop_F"].max(), 100)
ax.plot(x_l, np.polyval(coef, x_l), "--", color="#B5121B", linewidth=1.5,
        alpha=0.7, label=f"Tendência (ρ={rho_bonus:.3f}, p={p_bonus:.3f})")

patches = [mpatches.Patch(color=c, label=r) for r, c in CORES_REGIAO.items()]
ax.legend(handles=patches + [ax.get_lines()[0]],
          title="Região / Tendência", fontsize=9, title_fontsize=9)
ax.set_xlabel("Proporção de Concluintes Femininas por UF", fontsize=11)
ax.set_ylabel("Nota geral mediana por UF", fontsize=11)
ax.set_title(
    f"Proporção Feminina × Desempenho Geral por UF — ENEM 2024 (n={len(df_uf)})\n"
    f"Spearman ρ={rho_bonus:.3f}  |  p={p_bonus:.3f}",
    fontsize=12
)
ax.grid(alpha=0.25, linestyle="--")
plt.tight_layout()
p3 = os.path.join(DIR_PNG, "H3_scatter_propF_x_nota_geral_uf.png")
plt.savefig(p3, dpi=150)
plt.close()
print(f"  Salvo: {p3}")

# ─── Resumo final ────────────────────────────────────────────────────────────
print("\n" + "=" * 62)
print("RESUMO — H3: Desempenho por Sexo (Concluintes EM, UF-nível)")
print("=" * 62)
print(f"  Filtro        : TP_ST_CONCLUSAO in [1, 2]  (n={n_par:,})")
print(f"  Distribuição  : F={dist_sexo_global.get('F',0):,}  "
      f"M={dist_sexo_global.get('M',0):,}")
print(f"  Teste         : Mann-Whitney U (UFs por sexo dominante)")
if not np.isnan(U_stat):
    print(f"  U             : {U_stat:.2f}")
    print(f"  p-valor       : {p_mw:.4e}")
    print(f"  Decisão       : {'REJEITA H0 — diferença significativa entre sexos' if rejeita else 'NÃO rejeita H0 — sem diferença detectável no UF-nível'}")
else:
    print("  AVISO: todos os 27 UFs têm maioria feminina —")
    print("  Mann-Whitney inaplicável (grupo M vazio).")
print(f"\n  Bônus Spearman(prop_F × nota_geral): ρ={rho_bonus:.3f}  p={p_bonus:.4e}")
print(f"\n  LIMITAÇÃO: análise em nível ecológico (UF). A ausência de")
print(f"  join individual (LGPD) impede comparação direta M vs F.")
print(f"  O teste reflete diferenças entre UFs, não entre indivíduos.")
print("=" * 62)
