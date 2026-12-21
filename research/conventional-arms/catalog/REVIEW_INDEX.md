## Atualização da base consultável — 21 de dezembro de 2026, etapa 48

A base SQLite, o painel e o CSV da Biblioteca estão na etapa 48 (versões 28, 30 e 14). O denominador permanece fixo em **7.599 publicações**.

| Etapa | Antes | Atual | Ganho |
|---|---:|---:|---:|
| Texto recuperado | 1.961 | 1.967 | +6 |
| Identidade documental confirmada | 1.946 | 1.952 | +6 |
| Triagem total (bibliográfica e documental) | 1.981 | 2.463 | +482 |
| Métodos completos | 431 | 444 | +13 |
| Admissão F1–F6 | 56 | 60 | +4 |
| Registros numéricos | 1.127 | 1.179 | +52 |

**32,41% na triagem total**. A meta de 30% foi superada no indicador combinado. Há 1.951 triagens com identidade do documento integral confirmada (25,67%), 506 com identidade bibliográfica verificada sem corpo confirmado e seis com identidade pendente. 2.038 decisões estão concluídas e 425 pendentes. Não confundir a triagem bibliográfica baseada em DOI/título e resumo ou tipo documental explícito com leitura integral dos métodos. A identidade documental não foi promovida somente por DOI.

Foram revisados 25 estudos com métodos já lidos, admitidos quatro artigos (cinco braços experimentais, um protocolo reaproveitado), resolvidas cinco exclusões e recuperados seis textos integrais. Quatro suplementos foram consultados na revisão metodológica. O CSV recebeu 52 valores, dos quais 15 foram retidos por conflito de unidade, área de normalização ou condição de carga. A auditoria de 23 medições preexistentes manteve uma pendência de denominador. Uma retratação foi confirmada no aviso DOI 10.1016/j.scitotenv.2026.182127.

A busca de metadados em lotes é retomável, com registro por DOI e sem promoção automática de estados: [script de descoberta bibliográfica](catalog_batch_metadata.py). Um lote com evidências repetidas incompatíveis entre DOIs (100 registros) foi mantido fora das contagens até correção. Os registros de acesso e a qualidade numérica permanecem auditáveis no SQLite.

**Fonte de verdade: os três arquivos atuais da Biblioteca.** Os PSV e coverage.json versionados abaixo ainda são um snapshot anterior do repositório e não devem ser somados aos resultados atuais. O [delta auditável da etapa 48](etapa48-library-sync.json) registra números, hashes, delimitações e versões.

## Snapshot anterior do repositório — 18 de dezembro de 2026

O catálogo tem **7.599 publicações distintas**. Os cinco indicadores medem aspectos diferentes do acervo. Uma leitura anterior pode estar documentada mesmo que o arquivo ainda precise ser recuperado de novo.

| Etapa | Antes | Ganho | Total | Cobertura | Até 3.800 |
|---|---:|---:|---:|---:|---:|
| Texto recuperado | 1.599 | +42 | 1.641 | 21,59% | 2.159 |
| Identidade do texto confirmada | 1.467 | +75 | 1.542 | 20,29% | 2.258 |
| Triagem individual | 487 | +85 | 572 | 7,53% | 3.228 |
| Métodos lidos por inteiro | 218 | +14 | 232 | 3,05% | 3.568 |
| Artigo com controle F1–F6 | 47 | +1 | 48 | 0,63% | 3.752 |

Mais da metade equivale a 3.800 artigos. Essa referência permite acompanhar a cobertura. A admissão depende da configuração experimental encontrada, e o catálogo pode conter menos de 3.800 estudos elegíveis.

Entre os **48 artigos admitidos**, 47 têm identidade do texto confirmada, 40 têm leitura completa dos métodos registrada e 42 têm valores individuais associados a um controle. Ao exigir simultaneamente essas verificações e retirar os valores com alertas de qualidade, de independência ou de denominador, restam **45 relatos de 32 artigos para revisão comparativa**. Nenhum foi liberado automaticamente para calibrar o modelo.

## O que se pode consultar

* Os [48 artigos com controles](approved-F1-F6.psv) cobrem 52 vínculos entre artigo e família. Há 7 em F1, 9 em F2, 11 em F3, 15 em F4, 5 em F5 e 5 em F6. Um artigo pode testar mais de uma configuração.
* As [226 exclusões](excluded-F1-F6.psv) e [22 pendências](pending-F1-F6.psv) detalham decisões individuais do registro atual. A base completa integra também as triagens anteriores. Há 63 publicações com pendência explícita no histórico consolidado. A decisão de escopo vale para as seis montagens de referência.
* Os [68 relatos numéricos ligados a braços experimentais](registered-observations.psv) incluem 67 vinculados a controles e um protocolo auxiliar. Sete estão retidos. O campo `arm_family` identifica o experimento. O campo `families` descreve o artigo inteiro e pode ter mais de uma família, como ocorre em 13 linhas.
* Os [258 relatos complementares](context-observations.psv) conservam a condição, a unidade, a fonte e o local exato. Incluem 79 retidos, além de resultados úteis para comparar variantes dentro do mesmo artigo. Essas linhas também abrangem situações em que a fase ou a função de controle ainda é desconhecida.
* Os 326 relatos vêm de 60 publicações. Há valores calculados pelos autores, formas alternativas de expressar uma mesma medição e estimativas com populações sobrepostas. Três curvas existentes ficam separadas. Elas têm 75 pontos, dos quais 47 permanecem em quarentena por inconsistências na carga e na duração.
* Os [alertas editoriais](editorial-alerts.psv) associam cinco retratações a suas fontes. Os artigos e os quatro avisos presentes no catálogo ficam fora da seleção e das filas ativas. Esta conferência foi dirigida aos títulos que sinalizavam retratação.

## Como interpretar os números

No [controle de Pt/C](https://doi.org/10.3389/fchem.2023.1273161), a Tabela 1 da seção 3.7 informa um pico de 5,69 W/m³ em polarização, 840 mV em circuito aberto e 77 Ω por interrupção de corrente. Os três valores descrevem condições diferentes. A capacidade nominal do reator não resolve o volume usado no cálculo do pico. A eficiência coulômbica de 13,0% da tabela e a de 12,6% da seção 5 ficam retidas até confirmar as estatísticas.

Em [Ul et al.](https://doi.org/10.1002/jctb.7357), a Tabela 3 informa 7,0 mA e 480 mW para a escova de carbono. Se o máximo de corrente ocorrer com o resistor de 10 Ω do método, a potência calculada é (0,007 A)² × 10 Ω = 0,00049 W = 0,49 mW. A fonte continua registrada com sua unidade. A revisão deve verificar a escala e se os picos pertencem à mesma condição.

## Próximas filas — fonte SQLite da etapa 48

Há **5.632 publicações sem corpo de texto marcado**; 1.062 têm rota aberta indicada. Fila atual (chaves distintas): 5.402 recuperações, 15 confirmações de corpo/identidade, 124 leituras de métodos, 27 verificações de admissão e 21 lacunas de controles. A triagem bibliográfica preliminar orienta as recuperações de estudos primários; não significa métodos lidos. Um artigo histórico admitido ainda requer recuperação do corpo. Uma nova retratação foi confirmada e retirada das filas ativas.

## Reutilização dos dados

A base SQLite reúne as publicações, os experimentos, as fontes, as decisões, as cinco filas e as coordenadas das curvas. A tabela `guide` explica os campos. A consulta `first_actions` prioriza uma ação por publicação, `control_gaps` reúne os controles com lacunas, `comparison_review` reúne a seleção conservadora e `consistency_checks` contém 24 recálculos de cinco estudos. Os dados originais continuam disponíveis. As conversões alteram apenas a escala da unidade. Limite de intervalo, desvio, área de referência e fase do ensaio têm campos próprios.

Os [recibos de aquisição](acquisition.psv) registram o endereço, o tamanho e a impressão digital da fonte consultada. Nos 75 registros `web_text`, a impressão digital corresponde ao texto principal renderizado. Em um deles, o cabeçalho da editora fornece o DOI e o texto do PDF confirma o título. Os artigos integrais não são redistribuídos. A disponibilidade dos links pode mudar.

Para reconstruir localmente, use um nome de saída novo.

```sh
python3 scripts/build-conventional-catalog.py --check
python3 scripts/export-conventional-database.py MFC.sqlite
```

[Contagens auditadas](coverage.json) · [Registro de decisões](reviews.psv) · [Histórico anterior](BATCH_HISTORY.md)
