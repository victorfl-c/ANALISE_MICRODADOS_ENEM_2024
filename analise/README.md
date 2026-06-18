# Análise de Correlação de Spearman — Microdados ENEM 2024

**Disciplina:** Princípios e Técnicas de Análise Estatística Experimental  
**Fonte:** INEP — Microdados do ENEM 2024 (Junho 2025)

---

## Estrutura do projeto

```
analise/
├── 01_exploratory.py         # Análise exploratória e descritiva
├── 02_spearman_analysis.py   # Correlações de Spearman (notas + socioeconômico)
├── 03_stratified_analysis.py # Análise estratificada por escola e região
├── 04_visualization.py       # Geração de todos os gráficos
├── requirements.txt
├── README.md
├── resultados/               # CSVs intermediários gerados pelos scripts
└── graficos/                 # PNGs gerados (dpi=150)
```

---

## Como executar

### 1. Instalar dependências

```bash
pip install -r requirements.txt
```

### 2. Executar na sequência correta

Cada script usa CSVs produzidos pelo anterior. Execute sempre com a flag `-X utf8`
para evitar erros de encoding no Windows:

```bash
python -X utf8 01_exploratory.py
python -X utf8 02_spearman_analysis.py
python -X utf8 03_stratified_analysis.py
python -X utf8 04_visualization.py
```

> Tempo estimado de execução: ~15–25 min no total (maior parte em 02 e 03,
> que processam os ~4,3 M de registros em chunks de 50.000).

---

## Restrição crítica dos dados (LGPD)

O INEP dividiu os microdados em dois arquivos **sem chave de ligação em comum**
(decisão deliberada para cumprir a LGPD):

| Arquivo | Conteúdo |
|---|---|
| `PARTICIPANTES_2024.csv` | Perfil sociodemográfico + Questionário Q001–Q023 |
| `RESULTADOS_2024.csv` | Notas TRI + presença + tipo de escola do Censo Escolar |

Portanto, **não é possível correlacionar dados individuais de um arquivo com o outro**.
A estratégia adotada é:

- **Nível individual** (n ≈ 2,96 M): correlações *entre notas* (dentro de RESULTADOS).
- **Nível agregado por UF** (n = 27): mediana socioeconômica por UF × mediana de notas por UF.
  Trata-se de correlação ecológica — deve ser interpretada com cautela (falácia ecológica).

---

## Variáveis-chave (mapeamento 2024)

> **Atenção:** o questionário de 2024 tem 23 questões (Q001–Q023), diferente de edições
> anteriores. Os mapeamentos abaixo diferem das edições 2020–2022.

| Variável | Descrição | Escala |
|---|---|---|
| Q001 | Escolaridade do pai | A–G ordinal (A=nunca estudou; G=pós-grad); H=Não sei |
| Q002 | Escolaridade da mãe | idem Q001 |
| Q006 | Você possui renda? | A=Não; B=Sim (binária — NÃO é renda familiar) |
| **Q007** | **Renda familiar mensal** | **A–Q ordinal (A=sem renda; Q=acima de R$28.240)** |
| Q020 | Acesso à internet wi-fi em casa | A=Não; B=Sim (binária) |
| Q023 | Tipo de escola no EM | A=só pública → E=só privada; F=não frequentou |
| TP_DEPENDENCIA_ADM_ESC | Dep. administrativa da escola (RESULTADOS) | 1=Federal; 2=Estadual; 3=Municipal; 4=Privada |

---

## Principais resultados

### Correlações entre notas — nível individual (n = 2.962.302)

| Par | ρ | Interpretação |
|---|---|---|
| CH × LC | **0,787** | Forte |
| CN × CH | 0,653 | Forte |
| CN × LC | 0,644 | Forte |
| CH × MT | 0,627 | Forte |
| CN × MT | 0,622 | Forte |
| LC × MT | 0,620 | Forte |
| MT × Redação | 0,532 | Moderada |
| LC × Redação | 0,526 | Moderada |
| CH × Redação | 0,524 | Moderada |
| CN × Redação | 0,441 | Moderada |

Todos os 10 pares significativos após correção de Bonferroni (α/10 = 0,005).

### Correlações socioeconômicas × notas — nível UF (n = 27)

| Indicador | ρ com CN | ρ com MT | Significativo? |
|---|---|---|---|
| Internet (Q020) | **0,934** | **0,893** | Sim (Bonferroni) |
| Renda (Q007) | **0,848** | 0,766 | Sim (CN/LC/CH/MT); Não (Redação) |
| Escol. pai (Q001) | 0,584 | 0,493 | Sim (CN) |
| Escol. mãe (Q002) | 0,200 | 0,000 | Não |

### Testes de hipóteses

| Hipótese | Resultado | ρ obtido |
|---|---|---|
| H1 — Renda ↑ → notas ↑ | **CONFIRMADA** (UF-nível) | 0,848 (CN) |
| H2 — Escol. mãe ↑ → notas ↑ | Não confirmada ao nível UF | 0,200 (CN) |
| H3 — Internet ↑ → notas ↑ | **CONFIRMADA** (UF-nível) | 0,934 (CN) |
| H4 — MT × CN > 0,70 | Não confirmada | ρ = 0,622 |
| H5 — Redação < áreas obj entre si | **CONFIRMADA** | ρ_red=0,506; ρ_obj=0,659 |
| H6 — Correlações variam por região | **CONFIRMADA** | Norte/NE: ρ=0,33; Sul/SE/CO: ρ=0,70 |

---

## Gráficos gerados

| Arquivo | Descrição |
|---|---|
| `heatmap_correlacoes_notas.png` | Matriz de Spearman 5×5 entre as notas |
| `heatmap_socioec_x_notas_uf.png` | Correlações socioeconômico × notas (UF-nível) |
| `boxplot_notas_por_escola.png` | Distribuição das notas por tipo de escola |
| `scatter_rank_CH_LC.png` | Scatter de postos CH × LC (ρ=0,787) |
| `scatter_rank_CN_MT.png` | Scatter de postos CN × MT (ρ=0,622) |
| `barplot_notas_uf.png` | Nota mediana de Matemática por UF |
| `scatter_uf_renda_x_cn.png` | Renda × CN por UF (n=27) |
| `scatter_uf_internet_x_cn.png` | Internet × CN por UF (n=27) |

---

## Discussão metodológica

### Por que Spearman?

- As notas do ENEM são calculadas por TRI e **não seguem distribuição normal**.
- Variáveis socioeconômicas (Q007, Q001, Q002) são **ordinais**, não contínuas.
- O Spearman é **robusto a outliers** (trabalha com postos).

### Limitações

1. **Ausência de junção individual** (LGPD): as correlações socioeconômicas × notas
   são ecológicas (nível UF), não individuais. Correlações ecológicas tendem a ser
   infladas pelo efeito de composição regional.

2. **59,96% dos registros em RESULTADOS sem escola vinculada**: apenas participantes
   matriculados no Ensino Médio em 2024 têm `TP_DEPENDENCIA_ADM_ESC` preenchido
   (via Censo Escolar). Egressos de anos anteriores ficam com NaN.

3. **Q002 (escolaridade da mãe) fraca ao nível UF**: a variação entre estados na
   mediana de escolaridade materna é pequena comparada à variação na renda e internet,
   o que comprime o sinal ao nível agregado.

### Interpretação dos coeficientes ρ

| |ρ| | Classificação |
|---|---|
| < 0,20 | Desprezível |
| 0,20 – 0,39 | Fraca |
| 0,40 – 0,59 | Moderada |
| 0,60 – 0,79 | Forte |
| ≥ 0,80 | Muito forte |

---

## Citação dos dados

INSTITUTO NACIONAL DE ESTUDOS E PESQUISAS EDUCACIONAIS ANÍSIO TEIXEIRA.
*Microdados do Enem 2024*. Brasília: INEP, 2025.
Disponível em: https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/enem
