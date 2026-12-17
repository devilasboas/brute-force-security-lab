# Cenário 01 — Auditoria dos registros de autenticação FTP

**Metasploitable 2 · Análise realizada em 17/12/2026**

Encontrei três resultados de autenticação no histórico do FTP. Ao procurar o nome do serviço no log de autenticação do sistema, encontrei também as minhas próprias consultas. Depois de excluir as linhas com `sudo:`, **nenhuma ocorrência de `vsftpd` permaneceu no arquivo consultado**.

## Quais dados estavam disponíveis?

A [consulta à configuração](../images/15-configuracao-auditoria-ftp.png) retornou `xferlog_enable=YES` entre as opções pesquisadas. Essa diretiva habilita o registro de transferências. A leitura da configuração, sozinha, não confirma onde o serviço registra novas autenticações nem qual fuso aplica aos eventos.

Comparei os hashes SHA-256 do arquivo ativo e da [cópia preservada anteriormente](05-preparacao-logs-ftp.md). Os valores [coincidiram na coleta](../images/21-integridade-log-ftp.png). Os dez registros visíveis no [histórico do serviço](../images/16-registros-historicos-ftp.png) são de **20/05/2012**. Mantive os horários como aparecem no arquivo.

| O que contei em `/var/log/vsftpd.log` | Resultado | Evidência |
|---|---:|---|
| Linhas do arquivo | 10 | [Contagem total](../images/17-total-registros-ftp.png) |
| Conexões registradas | 7 | [CONNECT](../images/18-total-conexoes-ftp.png) |
| Falhas de autenticação | 1 | [FAIL LOGIN](../images/19-falhas-autenticacao-ftp.png) |
| Autenticações bem-sucedidas | 2 | [OK LOGIN](../images/20-sucessos-autenticacao-ftp.png) |

Uma conexão pode terminar antes da autenticação. Por isso, usei apenas os três registros com resultado explícito para analisar a sequência de logins.

## A falha foi seguida de sucesso na mesma conta?

| Horário registrado | Conta | Resultado | Intervalo desde o evento anterior |
|---|---|---|---|
| 15h12min39s | `metasploitable2` | Falha | — |
| 15h12min46s | `msfadmin` | Sucesso | 7 s |
| 15h13min10s | `msfadmin` | Sucesso | 24 s |

![Três resultados de autenticação registrados em 31 segundos](../images/22-analise-temporal-ftp.png)

Os três eventos vieram de `127.0.0.1`, o endereço de loopback da VM. A conta mudou entre a falha e o primeiro sucesso. Agrupar apenas por IP e horário teria associado o sucesso à conta errada. A amostra não demonstra falhas repetidas nem permite concluir que houve comprometimento.

## Limitações da correlação de logs e identificação de falsos positivos

Na [consulta inicial ao auth.log](../images/23-correlacao-auth-log.png), o campo `COMMAND` continha caminhos como `/var/log/vsftpd.log`. O processo que registrou essas linhas foi o `sudo`. Contá-las como eventos de FTP teria inflado o resultado com a própria atividade de investigação.

Refiz a busca no arquivo corrente inteiro, sem limitar a saída às últimas 15 linhas.

```bash
sudo grep -i 'vsftpd' /var/log/auth.log | grep -v 'sudo:'
sudo grep -i 'vsftpd' /var/log/auth.log | grep -vc 'sudo:'
```

![A primeira consulta não exibiu linhas e a contagem retornou zero](../images/24-filtro-auth-log.png)

O resultado mede linhas que contêm `vsftpd` e não contêm `sudo:`. O filtro atua sobre o texto completo de cada linha. Não examinei arquivos rotacionados nem mensagens registradas sob outros identificadores. Também não confirmei que o arquivo atual cobre maio de 2012. Por isso, não foi possível corroborar os três eventos históricos nessa segunda fonte.

## Como interpretar um alerta semelhante

Antes de associar falhas a um sucesso, eu verificaria se a conta, a origem, o serviço e o período coincidem. Para comparar fontes, também verificaria a cobertura de datas e o fuso de cada uma. Neste caso, os registros disponíveis sustentam uma falha isolada e dois sucessos em outra conta. A gravação de novos eventos pelo serviço permanece sem validação.

[Voltar ao projeto](../README.md)
