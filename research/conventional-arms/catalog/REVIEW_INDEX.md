## Atualização — 21 de dezembro de 2026, etapa 54

O catálogo mantém denominador fixo de **7.599 publicações**. A triagem passou a **5.507/7.599 (72,47%)**. Esta rodada não recuperou texto integral; confirmou uma identidade documental, acrescentou uma leitura completa de métodos e triou três resumos oficiais como pendentes.

| Dimensão | Antes | Atual | Ganho |
|---|---:|---:|---:|
| Texto recuperado | 1.969 | 1.969 | +0 |
| Identidade confirmada | 1.954 | 1.955 | +1 |
| Triagem | 5.504 | 5.507 | +3 |
| Métodos completos | 448 | 449 | +1 |
| Admissões F1–F6 | 60 | 60 | +0 |
| Medições | 1.267 em 184 publicações | 1.310 em 185 | +43 IDs em 1 artigo |

A identidade de **10.1016/j.elecom.2006.01.010** foi confirmada com metadados da Elsevier e cópia hospedada pela Penn State; a cópia está marcada *Article in Press*, não como versão final. O suplemento oficial da RSC confirmou os métodos completos de **10.1039/c6ta05770e**; a configuração de dois compartimentos com lactato e eletrodos PANI/CP, papel de carbono e feltro não corresponde às famílias. Em **10.1016/j.ese.2023.100251**, corrigiu-se o campo de alimentação de fed_batch para batch e fechou-se a pendência como exclusão. As três triagens novas permanecem pendentes: os resumos não documentam todos os requisitos F1–F6; no DOI 10.1016/j.cej.2019.123335, 154 e 90,4 mW/m² ficam como conflito literal, sem extração ou reconciliação.

As 43 medições de **10.1016/j.bioelechem.2015.05.002** vieram do manuscrito aceito **PMC4894060.1** e ficam todas como contexto. Treze faixas preservam o limite superior no campo de dispersão, identificado como intervalo publicado e não SD/SE; nenhum n foi inferido. Três ressalvas antigas de potência PANI foram atualizadas sem alterar valores, unidades ou dispersões.

As filas stale de **10.1016/j.elecom.2006.01.010**, **10.1039/c6ta05770e** e **10.1016/j.ese.2023.100251** foram removidas de queues, worklist, first_actions e fila_prioritaria. As filas relevantes ficam em 5.728 recover, 32 confirm e 87 methods. A SQLite passou por PRAGMA integrity_check (ok) e foreign_key_check (0 linhas); CSV principal, visão SQLite e painel candidato local têm 1.310 IDs únicos em 185 publicações. O JavaScript do painel candidato passou em node --check.

A [auditoria da etapa 54](MFC-revisao-cobertura-etapa54.csv), o [CSV das 43 medições](MFC-medicoes-etapa54.csv) e o [manifesto de sincronização](etapa54-library-sync.json) guardam fontes, localizadores, versões e ressalvas. Na Biblioteca, SQLite e CSV principal estão nas versões 36 e 19. O item Library do painel continua na v35: o candidato atualizado foi validado localmente, mas a gravação da versão do painel não foi concluída após o erro anterior not_found.

---

## Atualização da base consultável — 21 de dezembro de 2026, etapa 53

O denominador permanece em **7.599 publicações**. A triagem chegou a **5.504/7.599 (72,43%)**, com quatro novas decisões bibliográficas. Dois corpos integrais foram recuperados por perfis públicos atribuídos a coautores; duas leituras de métodos foram acrescentadas. Não houve novas admissões F1–F6.

| Etapa | Antes | Atual | Ganho |
|---|---:|---:|---:|
| Texto recuperado | 1.967 | 1.969 | +2 |
| Identidade documental confirmada | 1.952 | 1.954 | +2 |
| Triagem total | 5.500 | 5.504 | +4 |
| Métodos completos | 446 | 448 | +2 |
| Admissão F1–F6 | 60 | 60 | +0 |
| IDs numéricos | 1.259 em 183 artigos | 1.267 em 184 artigos | +8 IDs, +1 artigo |

**Métodos completos.** No artigo 10.1016/j.bioelechem.2011.02.002, o perfil público atribuído ao coautor Gilberto Martins fornece uma cópia cujo título, DOI, autores e páginas correspondem ao registro PubMed. O biossensor de câmara única usa ânodo de papel de carbono, cátodo ao ar de papel de carbono com Pt, Nafion 117 e água residuária doméstica substituída periodicamente. F2 é a configuração mais próxima, mas o artigo não documenta alimentação com acetato nem operação fed-batch. No artigo 10.1016/j.biortech.2009.05.061, a cópia atribuída ao coautor John Greenman descreve três colunas de MFC de 1 L em série hidráulica/recirculação, lixiviado de aterro com 1% de Na₂SO₄ e eletrodos de carbon veil. As configurações e o modo de alimentação não correspondem às referências F1–F6. Ambos foram excluídos; as rotas públicas e a ressalva sobre a versão/licença estão na [auditoria da etapa 53](MFC-revisao-cobertura-etapa53.csv).

**Triagem bibliográfica.** Além do artigo Wiley 10.1002/adsu.201800041, que continua pendente por falta de detalhes da pilha e alimentação, o resumo de 10.1016/j.biteb.2024.101929 fica pendente porque não define a configuração completa do comparador Nafion. O artigo 10.1016/j.cej.2016.08.094 foi excluído das famílias de referência: o resumo descreve glicose, haste de grafite com grânulos de grafite e operação MFC–Fenton para H₂O₂. A revisão 10.1016/j.scitotenv.2022.156691 foi triada como excluída após a confirmação do aviso formal de retratação do editor. Esses casos não aumentam corpo recuperado, identidade de texto integral ou métodos.

**Medições e ressalvas.** Oito linhas novas ficam como contexto e nenhuma como controle comparável. A densidade de corrente do biossensor é 282 ± 23 mA/m² em água residuária (BOD₅ 317 ± 15 mg O₂/L, 22 ± 2 °C, 1,53 ± 0,04 mS/cm, pH 6,9 ± 0,1); a área projetada do ânodo de 9 cm² vem da Tabela 1, mas a fonte não define o significado do “±” nem informa n. Para 10.1155/2014/186016, seis potenciais formais em dois pares redox vieram de CV non-turnover a pH 7, em 0,05 M de tampão fosfato sem meio de cultura, versus SCE: −0,42/−0,35 V a 10 °C, −0,44/−0,37 V a 20 °C e −0,46/−0,39 V a 30 °C. O limiar AND de 180 mW/m² permanece separado do máximo publicado de 1.600 mW/m². F1 continua pendente porque a renovação fed-batch durante os ciclos medidos não está demonstrada. Os valores e localizadores constam em [MFC-medicoes-etapa53.csv](MFC-medicoes-etapa53.csv).

**Filas e estado dos arquivos.** Foram removidas 215 entradas screen obsoletas, resolvidas duas entradas de recuperação após os corpos novos e fechadas quatro entradas recover bloqueadas por alerta editorial; recover fica em 5.729 itens e screen em zero. A fila bruta recover ainda contém 111 linhas já marcadas como texto integral e 19 com métodos completos; filtre pelo estado atual antes de escolher os próximos itens. A SQLite passou por PRAGMA integrity_check e não tem violações de chave estrangeira. SQLite, CSV principal e JSON do painel local têm 1.267 medições únicas em 184 publicações. O JavaScript do painel local passou em node --check, mas o conector não concluiu a gravação do HTML: a Biblioteca mantém MFC-progresso.html na v35. Consulte o [manifesto de sincronização da etapa 53](etapa53-library-sync.json) para versões e esse estado parcial.

---

## Histórico da etapa 52 — 21 de dezembro de 2026

O denominador permanece em **7.599 publicações**; a triagem mantém **5.500/7.599 (72,38%)**. Esta rodada encerrou uma pendência antiga já marcada como exclusão e acrescentou 14 registros numéricos. O artigo já tinha métodos completos e decisão de exclusão, então esses totais permanecem em 446 métodos e 60 admissões.

| Etapa | Antes | Atual | Ganho |
|---|---:|---:|---:|
| Texto recuperado | 1.967 | 1.967 | +0 |
| Identidade documental confirmada | 1.952 | 1.952 | +0 |
| Triagem total | 5.500 | 5.500 | +0 |
| Métodos completos | 446 | 446 | +0 |
| Admissão F1–F6 | 60 | 60 | +0 |
| Registros numéricos | 1.245 | 1.259 | +14 |

**Fila e decisão — DOI 10.1021/acsomega.9b04451.** A releitura do texto integral da [ACS](https://pubs.acs.org/doi/10.1021/acsomega.9b04451) confirma dois compartimentos separados por ponte salina, levedura/glicose no compartimento anódico, água com NaCl 0,4 N no catódico e placas de Ni, aço inoxidável, latão e grafite. O estudo não contém as montagens convencionais F1–F6: F1–F5 são sistemas de um domínio com materiais/aceitadores diferentes; F6 requer ferricianeto, acetato, feltro de carbono, cátodo de carbono sem catalisador e fed-batch. O registro de leitura foi encerrado como concluído e a exclusão de admissão foi mantida.

**Números e qualidade.** A Tabela 5 forneceu sete densidades de corrente mantidas como contexto e sete densidades de potência preservadas como retidas. O método descreve medição em curto-circuito, sem carga externa ou equação de potência. P/I na Tabela 5 implica 8,27–32,90 V, enquanto o texto descreve diferenças de potencial para Ni de cerca de 40–65 mV. A base guarda literalmente as potências em mW/m², sem conversão ou uso na calibração. O rótulo “C = 2 g/L” também foi preservado sem atribuir um significado não declarado.

O catálogo tinha **1.259 IDs numéricos únicos em 183 publicações**. A contagem anterior de 184 estava incorreta; a recontagem do SQLite, CSV principal e array de medições do painel confirma 183. A base SQLite está íntegra, sem violações de chave estrangeira; o painel contém 7.599 publicações e 1.259 medições, e seu JavaScript passou na checagem de sintaxe. O recibo anterior do XML OA do PMC e seu hash foram mantidos; o XML não foi baixado de novo nesta rodada. A [revisão dos 14 registros da etapa 52](MFC-revisao-metodos-etapa52.csv) e o [manifesto da etapa 52](etapa52-library-sync.json) registram condições, ressalvas, fila e versões.

---

## Histórico da etapa 51 — 21 de dezembro de 2026

O denominador permanece fixo em **7.599 publicações**. A triagem segue em **5.500/7.599 (72,38%)**. A revisão deste ciclo conferiu novamente os métodos de um candidato F6 já contado como leitura completa; por isso, o total de métodos permanece em 446. Nenhuma publicação foi admitida nesta etapa.

| Etapa | Antes | Atual | Ganho |
|---|---:|---:|---:|
| Texto recuperado | 1.967 | 1.967 | +0 |
| Identidade documental confirmada | 1.952 | 1.952 | +0 |
| Triagem total | 5.500 | 5.500 | +0 |
| Métodos completos | 446 | 446 | +0 |
| Admissão F1–F6 | 60 | 60 | +0 |
| Registros numéricos | 1.223 | 1.245 | +22 |

**Revisão de admissão — DOI 10.1039/d4ra08808e.** O texto integral oficial da [Royal Society of Chemistry](https://pubs.rsc.org/en/content/articlehtml/2025/ra/d4ra08808e) descreve reator de dois domínios, 320 mL totais, Nafion 117, acetato de sódio a 0,4 g/L, carga externa de 1.000 Ω e troca das duas soluções quando a tensão cai abaixo de 100 mV. A regra F6 do catálogo exige dois domínios, ferricianeto, acetato, ânodo de feltro de carbono, cátodo de carbono sem catalisador e operação fed-batch. O estudo confirma os domínios, o acetato e o controle de feltro, mas alterna ferricianeto e ferrocianeto, não identifica o material do cátodo e não explicita a classificação fed-batch. A admissão permanece pendente; nenhum braço recebeu família F1–F6.

**Dados e controle de qualidade.** Foram registradas 22 linhas rastreáveis: cinco densidades de potência, cinco densidades de corrente, dez resistências por EIS, uma tensão máxima e uma afirmação divergente na conclusão. Vinte linhas ficam como contexto e duas como retidas. A seção 3.4 informa **2,86 W/m²** para PPy–TiN/CS, enquanto a conclusão dá **2,44 W/m²** para esse mesmo braço. Os dois enunciados literais foram preservados sem média ou correção presumida. O total atual é 1.245 IDs numéricos únicos em 183 publicações.

A base SQLite passou pela verificação de integridade e não tem violações de chave estrangeira. O painel reflete 7.599 publicações e 1.245 medições; o JavaScript embutido passou pela checagem de sintaxe. O recibo de aquisição do XML OA do PMC e seu hash anterior foram preservados; o XML não foi materializado localmente nesta etapa. A [auditoria dos 22 registros da etapa 51](MFC-admissao-revisada-etapa51.csv) e o [manifesto de sincronização da etapa 51](etapa51-library-sync.json) registram os valores, pendências, versões e hashes.

---

## Histórico da etapa 50 — 21 de dezembro de 2026

O denominador permanece fixo em **7.599 publicações**. A triagem bibliográfica segue em **5.500/7.599 (72,38%)**, 940 acima da meta de 60%. Nesta etapa, quatro registros foram revisados documentalmente; dois métodos MFC foram lidos no suplemento oficial do editor e acrescentados à base.

| Etapa | Antes | Atual | Ganho |
|---|---:|---:|---:|
| Texto recuperado | 1.967 | 1.967 | +0 |
| Identidade documental confirmada | 1.952 | 1.952 | +0 |
| Triagem total | 5.500 | 5.500 | +0 |
| Métodos completos | 444 | 446 | +2 |
| Admissão F1–F6 | 60 | 60 | +0 |
| Registros numéricos | 1.179 | 1.223 | +44 |

**Resultados metodológicos.** Em DOI 10.1039/d5sc00944h, o suplemento §6 descreve MFC single-chamber de 28 mL, ânodo de carbon cloth e comparador Pt/C. O Pt/C é candidato F1, ainda pendente: o método informa efluente municipal + meio neutro, enquanto a definição de COD cita wastewater sintético baseado em acetato; o protocolo fed-batch e a exposição a ar ambiente não estão explícitos. Em DOI 10.1002/cbic.70477, o suplemento confirma célula de dois domínios com membrana PFSA, eletrodos de grafite, ferricianeto e lactato; nenhuma família F1–F6 corresponde. A fonte imprime “150 kW” e “680 kW to 3 kW” para cargas resistivas; esses valores ficaram textuais, sem conversão presumida para ohms.

**Dados numéricos e qualidade.** As 44 linhas novas são de contexto e não calibram controles: oito resultados do estudo 10.1039/d5sc00944h e 36 valores das Tabelas 1–2 do preprint 10.21203/rs.3.rs-2959021/v1. O CSV e a base agora têm 1.223 identificadores numéricos únicos, distribuídos por 182 publicações. Dois valores de corrente/potência da Tabela 1 foram retidos por conflito com §3.3; os demais mantêm unidade, condição, localizador e versão da fonte.

A leitura de métodos do preprint v1 10.21203/rs.3.rs-2959021/v1 continua fora da contagem completa: o próprio documento informa que os Apêndices A–C não estão disponíveis. O PDF do preprint de 10.1007/s11356-022-22467-1 foi lido, mas seus métodos não foram atribuídos ao DOI final sem vínculo formal entre versões. Nenhum novo braço F1–F6 foi admitido.

A base SQLite passou pela verificação de integridade e não tem violações de chave estrangeira. O painel reflete 446 métodos e 1.223 linhas numéricas; o JavaScript embutido passou pela checagem de sintaxe. O [manifesto da etapa 50](etapa50-library-sync.json) registra versões e hashes da Biblioteca, e o [CSV de revisão metodológica](etapa50-methods-review.csv) lista os quatro documentos, o escopo contado e as lacunas.

## Histórico da etapa 49 — 21 de dezembro de 2026

O denominador continua fixo em **7.599 publicações**. A etapa 49 verificou seis filas PubMed e atualizou a base SQLite e o painel salvos na Biblioteca.

| Etapa | Antes | Atual | Ganho |
|---|---:|---:|---:|
| Texto recuperado | 1.967 | 1.967 | +0 |
| Identidade documental confirmada | 1.952 | 1.952 | +0 |
| Triagem total (bibliográfica e documental) | 2.463 | 5.500 | +3.037 |
| Métodos completos | 444 | 444 | +0 |
| Admissão F1–F6 | 60 | 60 | +0 |
| Registros numéricos | 1.179 | 1.179 | +0 |

**72,38% do catálogo está triado**, 940 publicações acima da meta de 60%. Os seis lotes tinham 3.123 chaves distintas. Foram incorporadas 3.037 triagens bibliográficas: 3.035 com resumo individual do PubMed e duas com tipo documental explícito. Outras 86 ficaram fora da contagem: 75 sem DOI confirmado, oito sem resumo nem tipo suficiente, duas com divergência de título e uma sem decisão/registro-fonte. Não houve colisões de DOI ou chave entre os registros incorporados.

A comparação de títulos decodifica entidades HTML antes de retirar marcações, corrigindo falsos desencontros como fórmulas com subscritos e sobrescritos. As decisões são preliminares: 2.758 publicações continuam pendentes de texto integral/métodos; 279 foram excluídas da evidência experimental por tipo documental ou alerta editorial. Três retratações foram sinalizadas.

Texto integral, métodos completos, admissões e medições mantêm contagens próprias. Esta execução não acrescentou corpos recuperados, leituras de métodos, admissões F1–F6 ou linhas numéricas. O CSV de medições permanece na versão 14, com 1.179 linhas; um CSV bibliográfico separado registra os 3.123 registros dos seis lotes e seus resultados de conferência.

Na conclusão da etapa 49, os artefatos da Biblioteca estavam na [auditoria da etapa 49](etapa49-library-sync.json), que registra hashes, versões, critérios e pendências. O CSV bibliográfico separado permanece na Biblioteca junto à base e ao painel. Os PSV versionados e `coverage.json` abaixo são snapshots anteriores do repositório; não devem ser somados aos resultados atuais.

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
