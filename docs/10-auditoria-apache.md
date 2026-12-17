# Cenário 02 — Correlação entre os registros do Apache

**Resultado** · As 30 requisições se concentram em cinco horários. Em cada um deles, o Apache registrou um encerramento controlado no mesmo segundo exibido. O conjunto é compatível com atividade interna do servidor. Nenhuma das 30 linhas permite atribuir um resultado de login ao DVWA.

## 1. Classificação das requisições

Usei os dois arquivos preservados no [inventário do cenário Web](09-autenticacao-web.md). As contagens abaixo descrevem a mesma amostra de acesso sob critérios diferentes.

| Critério | Resultado | Evidência |
|---|---|---|
| Volume | 30 linhas de acesso e 12 linhas no log operacional | [30 · Contagens e campos HTTP](../images/30-analise-quantitativa-apache.png) |
| Método e resposta | 30 ocorrências de `OPTIONS` e 30 de HTTP 200 | [30 · Saída do terminal](../images/30-analise-quantitativa-apache.png) |
| Origem e identificação | 30 linhas de `127.0.0.1` e 30 com `internal dummy connection` | [31 · Origem e marcador interno](../images/31-origem-conexoes-internas-apache.png) |
| Datas | 10 em 20/05/2012, 10 em 16/12/2026 e 10 em 17/12/2026 | [32 · Contagem por data](../images/32-distribuicao-temporal-apache.png) |

A captura 30 inclui uma tentativa com erro de sintaxe, seguida da leitura correta do método no sexto campo. Na captura 31, a consulta de datas falhou por um erro no caminho. A captura 32 registra a consulta corrigida. Considerei somente as saídas válidas.

## 2. Eventos operacionais

As 12 linhas do arquivo de erros têm nível `notice`. Sete registram início ou retomada de operações e cinco registram o sinal `SIGWINCH`. No Apache 2.2, esse sinal solicita um encerramento controlado. A mensagem registra o pedido de encerramento e, isoladamente, não identifica quem o solicitou.

![33 · Sete mensagens de retomada das operações e cinco de encerramento](../images/33-eventos-operacionais-apache.png)

## 3. Comparação dos horários

Agrupei os acessos por segundo, preservei o deslocamento UTC e ordenei as datas cronologicamente na tabela. Calculei a coluna UTC apenas para o log de acesso.

| Data | Hora do acesso | Fuso | Hora em UTC | Acessos | Hora de SIGWINCH em error.log |
|---|---|---|---|---:|---|
| 20/05/2012 | 15:56:39 | −04:00 | 19:56:39 | 10 | 15:56:39 |
| 16/12/2026 | 09:02:35 | −05:00 | 14:02:35 | 5 | 09:02:35 |
| 16/12/2026 | 09:37:25 | −05:00 | 14:37:25 | 5 | 09:37:25 |
| 17/12/2026 | 12:26:03 | −03:00 | 15:26:03 | 5 | 12:26:03 |
| 17/12/2026 | 12:36:36 | −03:00 | 15:36:36 | 5 | 12:36:36 |

![34 · Grupos de requisições por horário e deslocamento UTC](../images/34-correlacao-temporal-apache.png)

**Limite da comparação** · O log operacional não exibe o fuso. As datas e horas locais coincidem nos cinco grupos, mas não há confirmação independente de que os dois arquivos usem a mesma referência de tempo. O histórico de 2012 também antecede o laboratório de 2026.

## 4. Como reproduzir as contagens na VM

Os comandos abaixo leem as cópias locais. Os arquivos brutos ficam fora do repositório. As posições dos campos se aplicam ao formato observado nesta amostra.

```bash
acesso=/root/backup-logs/apache/access-original.log
erros=/root/backup-logs/apache/error-original.log
sudo wc -l "$acesso" "$erros"
sudo awk '{print $6}' "$acesso" | sort | uniq -c
sudo awk -F'"' '{print $3}' "$acesso" | awk '{print $1}' | sort | uniq -c
sudo awk '{print $1}' "$acesso" | sort | uniq -c
sudo grep -c 'internal dummy connection' "$acesso"
sudo awk '{print $4}' "$acesso" | cut -d: -f1 | sort | uniq -c
sudo awk '{print $4, $5}' "$acesso" | sort | uniq -c
sudo grep 'SIGWINCH' "$erros"
```

## 5. Decisão de triagem

O Apache pode enviar requisições a si mesmo durante o gerenciamento de processos. O endereço local, o marcador interno e os horários de encerramento sustentam essa interpretação em conjunto. Classifiquei esses registros como atividade operacional provável e os mantive fora da contagem de logins.

Não adotaria uma exclusão geral de `OPTIONS` ou de `127.0.0.1`. Outros processos também podem gerar requisições locais. Para uma nova amostra, eu conferiria novamente a origem, a identificação do cliente, o contexto operacional e os eventos da aplicação antes de classificar os acessos.

**Referências** · [Apache — conexões internas](https://cwiki.apache.org/confluence/display/HTTPD/InternalDummyConnection) · [Apache 2.2 — encerramento controlado](https://httpd.apache.org/docs/2.2/stopping.html#gracefulstop)

[Inventário e fundamentos](09-autenticacao-web.md) · [Voltar ao projeto](../README.md)
