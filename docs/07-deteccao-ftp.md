# Cenário 01 — Detecção de falhas repetidas com Python

**Exercício com dados sintéticos.** A entrada contém 14 eventos fictícios em UTC. O programa lê apenas o CSV local, sem se conectar a servidores. Os resultados abaixo são a referência para reproduzir o exercício.

## Por que separar IP e conta?

No [histórico do FTP](06-auditoria-ftp.md), uma falha e dois sucessos ocorreram no mesmo IP em contas diferentes. As três primeiras linhas da [amostra sintética](../auditoria_ftp/eventos_sinteticos.csv) reproduzem esse padrão com identificadores fictícios. Associar os sucessos à conta que falhou levaria a uma conclusão errada.

## Como reproduzir

Na raiz do projeto, use Python 3.8 ou superior. O exercício usa apenas a biblioteca padrão.

```bash
python3 auditoria_ftp/analisar.py
python3 -B auditoria_ftp/test_analisar.py -v
```

O [analisador](../auditoria_ftp/analisar.py) ordena os eventos por horário e acompanha cada par de IP e conta separadamente. A cada evento, descarta falhas com mais de 60 segundos. Um sucesso encerra a sequência apenas para aquele par.

- **Prioridade média** quando a terceira falha entra na janela. Falhas adicionais não repetem o alerta enquanto a contagem permanece acima ou no limiar.
- **Prioridade alta** quando ocorre um sucesso e ao menos três falhas ainda estão na janela. O alerta indica uma sequência para investigar. A confirmação de comprometimento exige outras evidências.

Esses limites são escolhas didáticas. O intervalo inclui exatamente 60 segundos.

## Resultado esperado

| Hora UTC | IP | Conta | Prioridade | Motivo |
|---|---|---|---|---|
| 10:01:25 | 192.0.2.20 | conta_c | Média | Três falhas em 25 segundos |
| 10:01:35 | 192.0.2.20 | conta_c | Alta | Sucesso dez segundos depois do primeiro alerta |
| 10:05:00 | 192.0.2.50 | conta_e | Média | Três falhas em exatamente 60 segundos |

Os **três alertas** correspondem a **duas sequências**. O sucesso da conta_c às 10:01:15 veio de outro IP e não encerrou a sequência em 192.0.2.20. Na conta_d, a primeira e a terceira falhas estão separadas por 80 segundos. Nenhuma janela de 60 segundos contém as três.

Os [dez testes](../auditoria_ftp/test_analisar.py) cobrem a amostra, separação por conta e IP, limites de tempo, sucessos, repetição de alertas e uma entrada inválida.

## Triagem e limites

Para a conta_c, verificar se o titular reconhece o acesso e comparar o horário com os registros de sessão. Uma pessoa que corrige a própria senha pode produzir a mesma sequência. Para a conta_e, verificar se algum cliente autorizado está tentando usar uma configuração desatualizada.

A regra pressupõe eventos sem duplicação e horários comparáveis. Um IP compartilhado pode reunir pessoas distintas. Uma atividade distribuída entre várias origens pode passar despercebida. Antes de usar a regra em produção, medir a frequência normal de erros, revisar falsos positivos e avaliar controles como limitação de tentativas e autenticação multifator quando disponível.

## Validação experimental

Executei o analisador no Ubuntu utilizando Python 3.14.4,
com uma base sintética de 14 eventos de autenticação.

| Indicador | Resultado |
|---|---:|
| Eventos processados | 14 |
| Falhas de autenticação | 10 |
| Autenticações bem-sucedidas | 4 |
| Alertas de prioridade média | 2 |
| Alertas de prioridade alta | 1 |
| Testes automatizados aprovados | 10/10 |
| Tempo de execução dos testes | 0,004 s |

### Execução do analisador

![Resultado da análise](../images/25-execucao-analisador-python.png)

### Testes automatizados

![Validação dos testes unitários](../images/26-testes-unitarios-python.png)

Os resultados obtidos corresponderam aos critérios definidos
para os cenários sintéticos. A validação contempla os casos
implementados e não representa uma avaliação de eficácia em
ambientes de produção.

[Voltar ao projeto](../README.md)
