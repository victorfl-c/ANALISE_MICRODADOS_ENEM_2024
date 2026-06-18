# RESULTADOS DO EXPERIMENTO
## Correlação de Spearman nos Microdados do ENEM 2024

---

**Disciplina:** Princípios e Técnicas de Análise Estatística Experimental  
**Fonte dos dados:** INEP — Microdados do ENEM 2024 (publicação: junho 2025)  
**Data de análise:** 2026-06-16  
**Scripts executados:** 01_exploratory.py · 02_spearman_analysis.py · 03_stratified_analysis.py · 04_visualization.py  

---

## 1. Visão Geral dos Dados

| Item | Valor |
|---|---|
| Arquivo de participantes | PARTICIPANTES_2024.csv |
| Arquivo de resultados | RESULTADOS_2024.csv |
| Total de registros em PARTICIPANTES | 4.332.944 |
| Total de registros em RESULTADOS (com presença plena + redação válida) | 2.962.302 |
| Número de unidades federativas (UFs) | 27 |
| Restrição LGPD | Arquivos **sem chave de ligação** — correlações socioeconômicas × notas feitas ao nível agregado por UF |

> **Nível de análise:**  
> — Hipóteses H4 e H5: correlações **individuais** (n = 2.962.302)  
> — Hipóteses H1, H2, H3 e H6: correlações **ecológicas por UF** (n = 27)

---

## 2. Análise Exploratória

### 2.1 Estatísticas Descritivas das Notas
*(amostra exploratória: primeiros 100.000 registros de RESULTADOS, com 68.162 presentes em todas as áreas)*

| Área | n | Média | DP | Mín | Q1 | Mediana | Q3 | Máx |
|---|---|---|---|---|---|---|---|---|
| Ciências da Natureza (CN) | 68.162 | 494,3 | 79,0 | 0,0 | 431,7 | 488,7 | 550,6 | 867,2 |
| Ciências Humanas (CH) | 68.162 | 515,1 | 91,0 | 0,0 | 451,9 | 520,1 | 578,6 | 819,7 |
| Linguagens e Códigos (LC) | 68.162 | 527,5 | 68,1 | 0,0 | 487,9 | 533,8 | 573,9 | 795,8 |
| Matemática (MT) | 68.162 | 527,7 | 114,2 | 0,0 | 431,6 | 499,4 | 612,2 | 961,9 |
| Redação | 68.162 | 639,7 | 201,6 | 0,0 | 540,0 | 640,0 | 800,0 | 980,0 |

> As notas das áreas objetivas são calculadas por TRI — não seguem distribuição normal, o que justifica o uso do coeficiente de Spearman.

### 2.2 Distribuição de Renda Familiar (Q007) — amostra de 100.000 participantes

| Faixa de renda | Contagem | % |
|---|---|---|
| Nenhuma renda | 9.441 | 9,44 |
| Até R$ 1.412 (≤ 1 salário mínimo) | 33.750 | 33,75 |
| R$ 1.412 – 2.118 | 17.722 | 17,72 |
| R$ 2.118 – 2.824 | 7.440 | 7,44 |
| R$ 2.824 – 3.530 | 7.044 | 7,04 |
| R$ 3.530 – 4.236 | 5.354 | 5,35 |
| R$ 4.236 – 5.648 | 4.921 | 4,92 |
| R$ 5.648 – 7.060 | 3.737 | 3,74 |
| R$ 7.060 – 8.472 | 1.833 | 1,83 |
| R$ 8.472 – 9.884 | 1.342 | 1,34 |
| R$ 9.884 – 11.296 | 1.751 | 1,75 |
| R$ 11.296 – 12.708 | 786 | 0,79 |
| R$ 12.708 – 14.120 | 810 | 0,81 |
| R$ 14.120 – 16.944 | 898 | 0,90 |
| R$ 16.944 – 21.180 | 1.181 | 1,18 |
| R$ 21.180 – 28.240 | 735 | 0,74 |
| Acima de R$ 28.240 | 1.255 | 1,26 |

**Achado:** 43,19% dos participantes da amostra pertencem a famílias com renda de até 1 salário mínimo (incluindo sem renda). Apenas 1,26% estão na faixa mais elevada (> R$ 28.240).

### 2.3 Tipo de Escola no Ensino Médio (Q023) — amostra de 100.000 participantes

| Tipo | Contagem | % |
|---|---|---|
| Só pública | 76.971 | 76,97 |
| Parte pública / privada sem bolsa | 3.735 | 3,74 |
| Parte pública / privada com bolsa | 1.850 | 1,85 |
| Só privada sem bolsa | 13.635 | 13,64 |
| Só privada com bolsa | 3.512 | 3,51 |
| Não frequentou | 297 | 0,30 |

### 2.4 Nota Média por Tipo de Escola — RESULTADOS (amostra exploratória)

| Tipo de escola | CN | CH | LC | MT | Redação |
|---|---|---|---|---|---|
| Privada | 549,6 | 572,5 | 566,4 | 615,5 | 770,1 |
| Federal | 526,7 | 545,2 | 551,9 | 580,0 | 728,4 |
| Municipal | 490,5 | 518,9 | 533,1 | 535,9 | 634,4 |
| Estadual | 466,6 | 483,0 | 504,2 | 490,1 | 591,7 |

**Achado:** Escola privada supera a estadual em 83,1 pontos em CN, 89,5 em CH e 125,4 em MT. A escola federal ocupa sistematicamente o segundo lugar, sugerindo que o financiamento e a seletividade da rede federal aproximam-na do desempenho privado.

---

## 3. Correlações de Spearman Entre Notas (Nível Individual)

**Dataset:** 2.962.302 registros (RESULTADOS, após filtro de presença plena e redação não anulada)  
**Correção de Bonferroni:** α/10 = 0,005 (10 pares testados)  
**Todos os 10 pares são significativos** após correção de Bonferroni (p < 0,001 em todos os casos).

### 3.1 Tabela Completa (ordenada por ρ decrescente)

| Par | ρ | p-valor | Interpretação |
|---|---|---|---|
| CH × LC | **0,787** | p < 0,001 | Forte |
| CN × CH | 0,653 | p < 0,001 | Forte |
| CN × LC | 0,644 | p < 0,001 | Forte |
| CH × MT | 0,627 | p < 0,001 | Forte |
| CN × MT | 0,622 | p < 0,001 | Forte |
| LC × MT | 0,620 | p < 0,001 | Forte |
| MT × Redação | 0,532 | p < 0,001 | Moderada |
| LC × Redação | 0,526 | p < 0,001 | Moderada |
| CH × Redação | 0,524 | p < 0,001 | Moderada |
| CN × Redação | **0,441** | p < 0,001 | Moderada |

### 3.2 Matriz de Correlação de Spearman

|  | CN | CH | LC | MT | Redação |
|---|---|---|---|---|---|
| **CN** | 1,000 | 0,653 | 0,644 | 0,622 | 0,441 |
| **CH** | 0,653 | 1,000 | 0,787 | 0,627 | 0,524 |
| **LC** | 0,644 | 0,787 | 1,000 | 0,620 | 0,526 |
| **MT** | 0,622 | 0,627 | 0,620 | 1,000 | 0,532 |
| **Redação** | 0,441 | 0,524 | 0,526 | 0,532 | 1,000 |

**Principais achados:**
- O par CH × LC apresenta a maior correlação (ρ = 0,787, Forte), evidenciando um **cluster humanístico** coeso.
- As quatro áreas objetivas correlacionam-se mutuamente na faixa Forte (0,620–0,787).
- A Redação apresenta correlações sistematicamente menores com todas as áreas objetivas (0,441–0,532, Moderada).

---

## 4. Correlações Socioeconômicas × Notas (Nível Agregado por UF)

**Dataset:** 27 UFs (n=27)  
**Método:** Mediana socioeconômica por UF em PARTICIPANTES × mediana de notas por UF em RESULTADOS  
**Correção de Bonferroni:** α/20 = 0,0025 (4 indicadores × 5 notas = 20 pares)

### 4.1 Renda Familiar (Q007)

| Nota | ρ | p-valor | Sig. Bonferroni | Interpretação |
|---|---|---|---|---|
| CN | **0,848** | p = 2,44×10⁻⁸ | ✓ Sim | Muito forte |
| LC | 0,808 | p = 3,48×10⁻⁷ | ✓ Sim | Muito forte |
| CH | 0,790 | p = 9,75×10⁻⁷ | ✓ Sim | Forte |
| MT | 0,766 | p = 3,28×10⁻⁶ | ✓ Sim | Forte |
| Redação | 0,404 | p = 0,037 | ✗ Não | Moderada |

### 4.2 Escolaridade do Pai (Q001)

| Nota | ρ | p-valor | Sig. Bonferroni | Interpretação |
|---|---|---|---|---|
| CN | 0,584 | p = 0,001 | ✓ Sim | Moderada |
| CH | 0,545 | p = 0,003 | ✗ Não | Moderada |
| LC | 0,545 | p = 0,003 | ✗ Não | Moderada |
| MT | 0,493 | p = 0,009 | ✗ Não | Moderada |
| Redação | 0,122 | p = 0,544 | ✗ Não | Desprezível |

### 4.3 Escolaridade da Mãe (Q002)

| Nota | ρ | p-valor | Sig. Bonferroni | Interpretação |
|---|---|---|---|---|
| CN | 0,200 | p = 0,318 | ✗ Não | Desprezível |
| CH | 0,182 | p = 0,365 | ✗ Não | Desprezível |
| LC | 0,182 | p = 0,365 | ✗ Não | Desprezível |
| MT | 0,000 | p = 1,000 | ✗ Não | Desprezível |
| Redação | −0,028 | p = 0,890 | ✗ Não | Desprezível |

> **Nota:** A escolaridade materna apresenta variação inter-UF muito pequena (mediana=5 em 21 das 27 UFs), o que comprime artificialmente a correlação ao nível agregado.

### 4.4 Acesso à Internet (Q020)

| Nota | ρ | p-valor | Sig. Bonferroni | Interpretação |
|---|---|---|---|---|
| CN | **0,933** | p = 1,24×10⁻¹² | ✓ Sim | Muito forte |
| LC | 0,897 | p = 2,27×10⁻¹⁰ | ✓ Sim | Muito forte |
| MT | 0,893 | p = 3,64×10⁻¹⁰ | ✓ Sim | Muito forte |
| CH | 0,889 | p = 5,52×10⁻¹⁰ | ✓ Sim | Muito forte |
| Redação | 0,623 | p = 5,14×10⁻⁴ | ✓ Sim | Forte |

**Achado de destaque:** O acesso à internet por UF é o indicador mais fortemente correlacionado com as notas em todas as cinco áreas. ρ = 0,933 entre internet e CN constitui o maior valor em toda a análise.

---

## 5. Análise Estratificada

### 5.1 Correlações por Tipo de Escola (nível individual)

*(Registros com TP_DEPENDENCIA_ADM_ESC preenchido: ~1.180.676 — aprox. 40% do total com presença plena)*

| Tipo de escola | n | CH×LC | CN×MT | Redação×MT | Nível geral |
|---|---|---|---|---|---|
| Privada | 244.825 | **0,784** | **0,733** | 0,514 | Forte |
| Federal | 62.686 | 0,755 | 0,656 | 0,461 | Forte |
| Municipal | 6.687 | 0,748 | 0,571 | 0,476 | Forte/Moderada |
| Estadual | 866.478 | 0,738 | 0,450 | 0,419 | Forte/Moderada |

**Achado:** O par CN×MT mostra a maior variação entre tipos de escola (Privada: 0,733 vs. Estadual: 0,450). Nas escolas estaduais, Ciências da Natureza e Matemática estão mais "desconectadas" do que nas privadas, sugerindo que a estrutura curricular das redes públicas estaduais fragmenta mais o aprendizado das exatas.

### 5.2 Correlações Socioeconômicas × CN por Região (nível UF)

| Região | n (UFs) | Renda × CN (ρ) | p-valor | Internet × CN (ρ) | p-valor |
|---|---|---|---|---|---|
| Norte + Nordeste | 16 | 0,330 | p = 0,212 | **0,794** | p < 0,001 |
| Sul + Sudeste + Centro-Oeste | 11 | **0,699** | p = 0,017 | 0,773 | p = 0,005 |
| **Todas as regiões** | 27 | **0,848** | p < 0,001 | **0,933** | p < 0,001 |

**Achado:** A correlação Renda × CN é mais que o dobro no Sul/Sudeste/CO (ρ = 0,699) em comparação com o Norte/Nordeste (ρ = 0,330). Isso indica que, nas regiões mais pobres, a renda intra-regional explica menos a variância de desempenho — possivelmente porque a variação de renda entre os estados da região é menor e outros fatores (infraestrutura escolar, urbanização) dominam.

### 5.3 Desempenho por Unidade Federativa

**Top 3 por nota média em CN:**

| UF | Região | Média CN | Mediana CN | Média MT | Mediana MT |
|---|---|---|---|---|---|
| DF | Centro-Oeste | 517,6 | 516,8 | 551,8 | 527,6 |
| SC | Sul | 517,4 | 520,0 | 553,3 | 542,9 |
| SP | Sudeste | 516,0 | 517,0 | 560,4 | 552,4 |

**Bottom 3 por nota média em CN:**

| UF | Região | Média CN | Mediana CN | Média MT | Mediana MT |
|---|---|---|---|---|---|
| MA | Nordeste | 467,1 | 457,7 | 488,9 | 458,8 |
| PA | Norte | 469,9 | 461,3 | 485,3 | 456,2 |
| AM | Norte | 471,8 | 462,7 | 483,8 | 454,4 |

A amplitude entre o estado com maior nota mediana de CN (SC: 520,0) e o menor (AM: 462,7) é de **57,3 pontos** — diferença substancial para um exame calibrado em TRI.

---

## 6. Sumário de Hipóteses

| ID | Hipótese | Nível | ρ principal | p-valor | Resultado |
|---|---|---|---|---|---|
| H1 | Renda (Q007) correlaciona-se positivamente com notas por UF | UF (n=27) | 0,848 (CN) | 2,44×10⁻⁸ | ✓ Confirmada |
| H2 | Escolaridade da mãe (Q002) correlaciona-se positivamente com notas por UF | UF (n=27) | 0,200 (CN) | 0,318 | ✗ Não confirmada |
| H3 | Acesso à internet (Q020) correlaciona-se positivamente com notas por UF | UF (n=27) | 0,933 (CN) | 1,24×10⁻¹² | ✓ Confirmada |
| H4 | Correlação Spearman MT × CN > 0,70 (nível individual) | Individual (n=2.962.302) | 0,622 | p < 0,001 | ✗ Não confirmada |
| H5 | Redação apresenta correlação menor com áreas objetivas do que elas entre si | Individual | ρ_red=0,506 vs ρ_obj=0,659 | — | ✓ Confirmada |
| H6 | Intensidade das correlações socioeconômicas varia entre regiões | UF por região | Norte/NE: 0,330; Sul/SE/CO: 0,699 | — | ✓ Confirmada |

**Resumo:** 4 de 6 hipóteses confirmadas.

---

## 7. Interpretação dos Gráficos

### 7.1 `heatmap_correlacoes_notas.png` — Mapa de calor: Spearman entre notas (individual)

O heatmap 5×5 revela dois agrupamentos visuais distintos: as quatro áreas objetivas (CN, CH, LC, MT) formam um bloco de correlações elevadas (0,620–0,787), com CH e LC no centro como o par mais coeso. A Redação destaca-se como célula mais fria da matriz — todas as suas correlações ficam abaixo de 0,533, demonstrando que a competência de escrita avaliada no ENEM capta uma dimensão de habilidade parcialmente distinta das demais. O gradiente de cores deixa imediatamente visível que CH × LC é o par mais forte e CN × Redação o mais fraco.

### 7.2 `heatmap_socioec_x_notas_uf.png` — Mapa de calor: socioeconômico × notas por UF

O gráfico expõe três linhas de comportamento radicalmente diferentes: Internet (linha superior) apresenta cor intensa em toda a extensão (ρ entre 0,623 e 0,933); Renda (segunda linha) exibe cores fortes para as áreas objetivas e cor moderada para Redação; Escolaridade do pai mostra intensidade moderada apenas em CN; Escolaridade da mãe apresenta cores quase neutras em toda a linha, indicando ausência de correlação ao nível UF. O contraste entre Internet e Escolaridade da mãe é o achado mais saliente do painel.

### 7.3 `boxplot_notas_por_escola.png` — Distribuição de notas por tipo de escola

Quatro grupos de boxplots dispostos por área revelam hierarquia consistente: Privada > Federal > Municipal > Estadual em todas as áreas, com ampliação da distância em Matemática e Redação. Os bigodes dos grupos públicos estaduais são mais comprimidos na parte superior, indicando menor proporção de notas muito altas. A mediana de Redação para escolas privadas (~700) supera a mediana das estaduais (~540) em 160 pontos — uma diferença de quase um desvio padrão.

### 7.4 `scatter_rank_CH_LC.png` — Scatter de postos: CH × LC (ρ = 0,787)

A nuvem de pontos apresenta padrão quase linear com pouca dispersão, confirmando a forte associação monotônica entre as duas áreas humanísticas. Candidatos com baixo posto em CH raramente obtêm posto alto em LC e vice-versa. O padrão sugere que competências de leitura crítica e interpretação de texto perpassam ambas as áreas de forma integrada.

### 7.5 `scatter_rank_CN_MT.png` — Scatter de postos: CN × MT (ρ = 0,622)

Comparado ao par CH × LC, a nuvem é visivelmente mais dispersa, justificando o valor menor de ρ. Existem grupos notáveis de candidatos com posto elevado em MT mas moderado em CN (e vice-versa), indicando que a especialização em álgebra/geometria nem sempre acompanha domínio de química e biologia. Este resultado é central para a rejeição de H4.

### 7.6 `barplot_notas_uf.png` — Nota mediana de MT por UF

O gráfico de barras horizontais expõe a clivagem geográfica: as seis barras mais longas pertencem a SP, SC, MG, DF, ES e PR (Sul-Sudeste-CO), enquanto as menores pertencem a AM, AP, PA e MA (Norte-Nordeste). A distância entre SP (mediana 552,4) e AM (mediana 454,4) é de 98 pontos — praticamente um desvio padrão da distribuição nacional.

### 7.7 `scatter_uf_renda_x_cn.png` — Scatter: Renda mediana × CN mediana por UF (n=27)

Os 27 pontos descrevem uma relação monotônica positiva nítida (ρ = 0,848). Os estados do Norte e Nordeste concentram-se no quadrante inferior-esquerdo (baixa renda, baixo CN), enquanto SP, SC e DF ocupam o quadrante superior-direito. Não há outliers evidentes, sugerindo que a relação renda–desempenho é consistente em todo o território. A inclinação acentuada reforça a importância socioeconômica como determinante do desempenho agregado.

### 7.8 `scatter_uf_internet_x_cn.png` — Scatter: Internet × CN mediana por UF (n=27)

A nuvem de pontos é ainda mais linear que a do gráfico de renda, com ρ = 0,933. Dois outliers à esquerda — AM e AC (proporção de internet em torno de 0,66–0,71) — distanciam-se do restante do grupo, mas não quebram a tendência. A quase-perfeita relação monotônica sugere que a infraestrutura digital é um proxy robusto do desenvolvimento socioeconômico regional e está fortemente ligada ao desempenho educacional agregado da UF.

---

## 8. Discussão Metodológica

### 8.1 Por que Spearman?
As notas do ENEM são calculadas por TRI (Teoria de Resposta ao Item) e não seguem distribuição normal — apresentam assimetria e caudas pesadas. As variáveis socioeconômicas (Q007, Q001, Q002) são ordinais. O coeficiente de Spearman é a escolha adequada porque (a) não pressupõe normalidade, (b) opera sobre postos e é robusto a outliers, e (c) captura qualquer relação monotônica, não apenas linear.

### 8.2 Falácia ecológica
As correlações H1–H3 e H6 são **ecológicas** (nível UF, n=27). Correlações ecológicas tendem a ser infladas em relação às correlações individuais correspondentes, porque a agregação geográfica elimina variância intra-UF e amplifica o sinal entre-UFs. Os coeficientes reportados **não devem ser extrapolados para o nível individual**.

### 8.3 Limitações identificadas
1. **Ausência de chave de ligação (LGPD):** impede correlações individuais socioeconômico × notas, o que é a limitação principal do estudo.
2. **59,96% dos registros sem escola vinculada:** a análise por tipo de escola cobre apenas ~40% dos participantes com presença plena — os inscritos que não eram alunos do Ensino Médio regular em 2024 (egressos de anos anteriores) ficam excluídos.
3. **Q002 quase invariante ao nível UF:** a mediana de escolaridade materna é 5 (Ensino Médio completo) em 21 das 27 UFs, comprimindo artificialmente ρ na análise agregada.
4. **Pequeno n para correlações regionais:** Norte+Nordeste tem apenas 16 UFs e Sul+Sudeste+CO apenas 11, reduzindo o poder estatístico das comparações regionais.

---

## 9. Conclusão

O experimento processou **2.962.302 registros individuais** (RESULTADOS com presença plena) e **4.332.944 registros de participantes** (PARTICIPANTES), produzindo análises em dois níveis complementares.

**Nível individual:** Todas as áreas do ENEM correlacionam-se positivamente entre si, com intensidade Forte para os pares objetivos (ρ entre 0,620 e 0,787) e Moderada para pares envolvendo Redação (ρ entre 0,441 e 0,532). O par CH × LC (ρ = 0,787) é o mais coeso, sugerindo um fator humanístico latente. H4 não foi confirmada — MT × CN ficou em ρ = 0,622, abaixo do limiar de 0,70.

**Nível UF:** O acesso à internet emerge como o correlato mais forte do desempenho agregado (ρ = 0,933 com CN) — acima até da renda familiar (ρ = 0,848). A escolaridade materna, diferentemente do esperado, não apresentou correlação significativa ao nível UF, provavelmente por falta de variância inter-UF suficiente nessa variável. A análise regional (H6) demonstra que a correlação renda–desempenho é mais do que duas vezes mais intensa no Sul/Sudeste/CO (ρ = 0,699) do que no Norte/Nordeste (ρ = 0,330), revelando que o mecanismo pelo qual renda se traduz em desempenho é geograficamente heterogêneo.

---

## 10. Arquivos Gerados

### Resultados (analise/resultados/)

| Arquivo | Conteúdo |
|---|---|
| `01_estatisticas_notas.csv` | Descritivas das 5 notas (amostra 100k) |
| `01_distribuicao_renda_q007.csv` | Frequência e % por faixa de renda |
| `01_agregado_uf_participantes.csv` | Medianas socioeconômicas por UF |
| `01_agregado_uf_resultados.csv` | Medianas de notas por UF |
| `02_spearman_entre_notas.csv` | ρ entre todos os pares de notas (n=2.962.302) |
| `02_spearman_socioec_x_notas_uf.csv` | ρ socioeconômico × notas (n=27) |
| `02_dados_agregados_uf.csv` | Tabela consolidada UF-nível |
| `03_spearman_por_tipo_escola.csv` | ρ entre notas estratificado por escola |
| `03_notas_por_uf.csv` | Médias e medianas de notas por UF + região |
| `03_socioec_por_uf.csv` | Indicadores socioeconômicos por UF + região |
| `03_spearman_por_regiao.csv` | ρ socioeconômico × CN por grupo regional |

### Gráficos (analise/graficos/)

| Arquivo | Descrição |
|---|---|
| `heatmap_correlacoes_notas.png` | Matriz Spearman 5×5 entre notas |
| `heatmap_socioec_x_notas_uf.png` | Correlações socioeconômico × notas (UF) |
| `boxplot_notas_por_escola.png` | Notas por tipo de escola |
| `scatter_rank_CH_LC.png` | Postos CH × LC (ρ=0,787) |
| `scatter_rank_CN_MT.png` | Postos CN × MT (ρ=0,622) |
| `barplot_notas_uf.png` | MT mediana por UF |
| `scatter_uf_renda_x_cn.png` | Renda × CN por UF (n=27) |
| `scatter_uf_internet_x_cn.png` | Internet × CN por UF (n=27) |

---

## 11. Referência

INSTITUTO NACIONAL DE ESTUDOS E PESQUISAS EDUCACIONAIS ANÍSIO TEIXEIRA.
*Microdados do Enem 2024*. Brasília: INEP, 2025.
Disponível em: https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/enem

---

*Documento gerado em 2026-06-16 a partir dos CSVs produzidos pelos scripts analise/01–04.*
