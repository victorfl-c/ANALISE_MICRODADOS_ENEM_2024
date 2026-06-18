

ESPECIFICAÇÕES DO PROJETO

**Análise de Correlação de Spearman nos Microdados do ENEM 2024**

 

Disciplina: Princípios e Técnicas de Análise Estatística Experimental  
Fonte de dados: INEP – Microdados ENEM 2024

# **1\. Visão Geral do Projeto**

Este projeto propõe a aplicação do Coeficiente de Correlação de Spearman para investigar a intensidade e a direção das associações monotônicas entre variáveis socioeconômicas e o desempenho dos participantes no Exame Nacional do Ensino Médio (ENEM) 2024, a partir dos microdados públicos disponibilizados pelo INEP.

A escolha do ENEM 2024 como base empírica é justificada pela riqueza e profundidade dos microdados, que incluem tanto as notas obtidas em cada área do conhecimento quanto informações do questionário socioeconômico respondido pelos candidatos no momento da inscrição.

# **2\. Justificativa Metodológica: Por que Spearman?**

## **2.1 Natureza dos dados do ENEM**

Os microdados do ENEM apresentam características que tornam o coeficiente de Pearson inadequado e o Spearman mais apropriado:

* **Escalas ordinais:** Variáveis ordinais no questionário socioeconômico:

* Renda familiar codificada em faixas (ex.: A \= até R$ 1.320 / mês, B \= de R$ 1.320 até R$ 1.980 / mês, etc.)

* Escolaridade dos pais em categorias ordenadas

* **Não-normalidade:** Distribuição não-normal das notas:

* As notas do ENEM são calculadas por TRI e não seguem distribuição gaussiana

* Pesquisas confirmam que dados educacionais e psicológicos tendem a ser não-normais \[1\]

* **Outliers:** Presença de outliers:

* Candidatos com desempenho atípico podem inflar artificialmente o Pearson

* O Spearman é robusto a valores extremos por trabalhar com postos (ranks) \[2\]

## **2.2 Embasamento Teórico**

O Coeficiente de Correlação de Spearman (ρ ou rs) é uma medida não-paramétrica de dependência estatística entre o ranqueamento de duas variáveis. Enquanto Pearson avalia relações lineares, o Spearman avalia relações monotônicas — ou seja, qualquer relação em que uma variável tende a aumentar (ou diminuir) consistentemente conforme a outra aumenta, sem que essa relação precise ser linear \[3\].

A fórmula clássica para o caso sem empates é:

**ρ \= 1 − (6 × Σdi²) / (n × (n² − 1))**

Onde di é a diferença entre os postos de cada par de observações e n é o número de pares.

A significância estatística é testada com a hipótese nula H₀: ρ \= 0 (ausência de correlação), utilizando a estatística t com n−2 graus de liberdade \[4\].

# **3\. Revisão de Literatura**

## **3.1 Correlações entre áreas do ENEM**

Estudo publicado no arXiv (Ferreira et al., 2016\) calculou correlações de Pearson entre as notas das cinco áreas do ENEM 2013 em escolas brasileiras, encontrando correlações muito elevadas (r \> 0,85 entre todas as áreas). A correlação mais forte foi entre Ciências Humanas e Ciências da Natureza (r \= 0,95) e a mais fraca entre Redação e Matemática (r \= 0,86) \[5\]. Esses resultados indicam que uma análise de Spearman entre as áreas ao nível do participante individual pode revelar padrões monotônicos ainda mais robustos.

## **3.2 Fatores socioeconômicos e desempenho**

Revisão sistemática da literatura (Castro et al., 2021\) publicada na Revista Brasileira de Informática na Educação identificou os principais determinantes do desempenho no ENEM ao longo de uma década de pesquisas. Os resultados apontam que os fatores mais relevantes são de natureza socioeconômica, com destaque para renda familiar, idade, sexo, raça e escolaridade dos pais \[6\].

Pesquisa da FGV e USP (2021) sobre o ENEM 2018 demonstrou que 68% da variância das notas na prova objetiva pode ser explicada por variáveis socioeconômicas. Municípios com maior concentração de famílias de alta renda e mães com mais anos de estudo apresentaram médias significativamente superiores \[7\].

Estudo realizado com 51.091 estudantes do Rio Grande do Norte no ENEM 2022, utilizando análise SHAP sobre modelos preditivos, confirmou que escolaridade dos pais, renda familiar e tipo de escola (pública vs. privada) formam um 'abismo de oportunidades' que polariza os resultados educacionais \[8\].

## **3.3 Aplicação de Spearman em dados educacionais**

Sato et al. (2021), em artigo publicado na PMC, aplicaram correlações de Spearman par a par para avaliar diferenças na importância de variáveis entre ciclos educacionais no Brasil. Todos os coeficientes foram significativos (p \< 0,01), com rs \= 0,808 entre Anos Iniciais e Anos Finais do Ensino Fundamental, e rs \= 0,533 entre Anos Iniciais e Ensino Médio \[9\]. Esse trabalho demonstra precedente direto de uso do Spearman em dados educacionais brasileiros.

# **4\. Variáveis do Estudo**

## **4.1 Variáveis de desempenho (dependentes)**

| Variável | Descrição | Tipo | Papel no Estudo |
| ----- | ----- | ----- | ----- |
| NU\_NOTA\_CN | Nota Ciências da Natureza | Contínua (TRI) | Dependente |
| NU\_NOTA\_CH | Nota Ciências Humanas | Contínua (TRI) | Dependente |
| NU\_NOTA\_LC | Nota Linguagens e Códigos | Contínua (TRI) | Dependente |
| NU\_NOTA\_MT | Nota Matemática | Contínua (TRI) | Dependente |
| NU\_NOTA\_REDACAO | Nota Redação | Contínua (0–1000) | Dependente |

## **4.2 Variáveis socioeconômicas (independentes)**

| Variável | Descrição | Tipo | Papel no Estudo |
| ----- | ----- | ----- | ----- |
| Q006 | Renda familiar mensal | Ordinal (A–Q) | Independente |
| Q001 | Escolaridade do pai | Ordinal (A–G) | Independente |
| Q002 | Escolaridade da mãe | Ordinal (A–G) | Independente |
| Q025 | Acesso à internet em casa | Nominal (A–B) | Independente |
| TP\_ESCOLA | Tipo de escola (pública/privada) | Nominal | Controle |
| TP\_COR\_RACA | Raça/cor autodeclarada | Nominal | Controle |
| TP\_SEXO | Sexo | Nominal | Controle |
| SG\_UF\_PROVA | Unidade Federativa | Nominal | Controle |

# **5\. Hipóteses do Estudo**

## **5.1 Hipóteses principais**

**H1 — Renda e desempenho**

| H₀: Não há correlação monotônica entre renda familiar (Q006) e nota média das áreas objetivas. |
| :---- |
| H₁: Existe correlação positiva significativa entre renda familiar e desempenho (ρ \> 0, p \< 0,05). |
| Embasamento: Pesquisa FGV/USP (2021) mostra que 68% da variância das notas é explicada por fatores socioeconômicos, com destaque para renda. |

**H2 — Escolaridade da mãe e desempenho**

| H₀: Não há correlação monotônica entre escolaridade da mãe (Q002) e nota média. |
| :---- |
| H₁: Existe correlação positiva significativa entre escolaridade da mãe e desempenho (ρ \> 0, p \< 0,05). |
| Embasamento: Revisão sistemática identifica escolaridade dos pais como segundo fator mais relevante após renda. |

**H3 — Acesso à internet e desempenho**

| H₀: Não há associação entre acesso à internet (Q025) e desempenho. |
| :---- |
| H₁: Candidatos com acesso à internet apresentam postos de desempenho significativamente maiores. |
| Embasamento: Estudo sobre COVID-19 no Pará registrou 20% de aumento nos escores entre estudantes com acesso a computador e internet. |

## **5.2 Hipóteses secundárias (correlações entre áreas)**

* H4: Há correlação positiva forte entre nota de Matemática e Ciências da Natureza (ρ \> 0,7)

* H5: A Redação apresenta correlação mais fraca com as demais áreas do que as áreas objetivas entre si

* H6: A intensidade das correlações entre fatores socioeconômicos e desempenho varia por região geográfica (UF)

# **6\. Delineamento Metodológico**

## **6.1 Tipo de estudo**

Estudo observacional, descritivo-analítico, com delineamento transversal, baseado em dados secundários (microdados públicos INEP, ENEM 2024).

## **6.2 Amostragem**

* Universo: todos os participantes do ENEM 2024 que realizaram as provas (presentes em todos os dias)

* Filtro inicial: excluir ausentes (TP\_PRESENCA\_CN \= 0\) e notas zeradas por irregularidade

* Para análises iniciais/testes: usar amostra aleatória estratificada por UF (n \= 50.000)

* Para análise final: processar base completa por chunks (leitura parcial com pandas)

## **6.3 Procedimentos de análise**

1. Análise exploratória e descritiva: distribuição das variáveis, boxplots por grupo, histogramas das notas

2. Teste de normalidade (Shapiro-Wilk para subamostras): justificativa formal para uso do Spearman

3. Cálculo do coeficiente ρ de Spearman para cada par de variáveis (scipy.stats.spearmanr)

4. Teste de significância (p-valor, α \= 0,05) para cada coeficiente calculado

5. Heatmap de correlações e gráficos de dispersão de postos para os pares mais relevantes

6. Análise estratificada por tipo de escola e região para investigar H6

## **6.4 Critérios de interpretação do ρ**

| Valor de |ρ| | Interpretação |
| ----- | ----- |
| 0,00 – 0,19 | Correlação desprezível |
| 0,20 – 0,39 | Correlação fraca |
| 0,40 – 0,59 | Correlação moderada |
| 0,60 – 0,79 | Correlação forte |
| 0,80 – 1,00 | Correlação muito forte |

# **7\. Entregáveis do Projeto**

## **7.1 Scripts Python**

* **EDA:** 01\_exploratory.py

* Leitura dos microdados com pandas (chunks para memória)

* Tabelas descritivas e distribuições das variáveis selecionadas

* **Análise principal:** 02\_spearman\_analysis.py

* Cálculo de todos os coeficientes rs e p-valores

* Matriz de correlações e heatmap

* **Análise estratificada:** 03\_stratified\_analysis.py

* Correlações por tipo de escola e por região

* **Visualizações:** 04\_visualization.py

* Gráficos de dispersão de postos, boxplots, mapas regionais

## **7.2 Relatório técnico**

* Documento com introdução, justificativa, metodologia, resultados e conclusões

* Tabelas de correlações com ρ, p-valor e interpretação

* Discussão relacionando resultados com a literatura revisada

## **7.3 Apresentação**

* Slides sintéticos com os principais achados

* Heatmaps e gráficos de alta qualidade para projeção

# **8\. Referências**

**\[1\]** Hittner, J. B. et al. Reducing Bias and Error in the Correlation Coefficient Due to Nonnormality. It is more common for educational and psychological data to be nonnormal than to be approximately normal. Science.gov.

**\[2\]** ScienceDirect Topics. Spearman's Rank Correlation Coefficient. The Spearman rank correlation is especially useful when data contain an outlier which can strongly, and inappropriately, increase the magnitude of the Pearson coefficient.

**\[3\]** Wikipedia. Spearman's rank correlation coefficient. It is a nonparametric measure of rank correlation; it assesses how well the relationship between two variables can be described using a monotonic function. 2026\.

**\[4\]** ArXiv. Shedding Light on Black Box ML Algorithms. Spearman's rho is applicable to non-linear relations between monotonic and at least ordinal variables. 2018\.

**\[5\]** Ferreira, S. C. et al. Universality, Correlations, and Rankings in the Brazilian Universities National Admission Examinations. ScienceDirect / arXiv. 2016\.

**\[6\]** Castro, V. G. et al. Fatores que podem interferir no desempenho de estudantes no ENEM: uma revisão sistemática da literatura. Revista Brasileira de Informática na Educação. 2021\.

**\[7\]** FGV / USP. Impacto das variáveis socioeconômicas no desempenho do Enem: uma análise espacial e sociológica. Revista de Administração Pública. 2021\. \[CNN Brasil, 2021\]

**\[8\]** Preprint SciELO. Uma análise explicável e preditiva do ENEM no Rio Grande do Norte. 2024\.

**\[9\]** Sato, J. R. et al. Assessing the educational performance of different Brazilian school cycles using data science methods. PMC / PLoS ONE. 2021\.