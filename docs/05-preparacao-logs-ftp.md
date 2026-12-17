# Cenário 01 — Preparação e preservação dos registros de FTP

**17 de dezembro de 2026 · Metasploitable 2 e Kali Linux**

Antes de analisar eventos de autenticação, conferi os endereços das máquinas, comparei os relógios e preservei uma cópia do log do FTP. A primeira leitura revelou um detalhe importante. **Todos os dez eventos visíveis eram de 20 de maio de 2012.** Separei esse histórico dos resultados do laboratório de dezembro de 2026.

## Ambiente no momento da coleta

| Máquina | Interface | IPv4 observado | Evidência |
|---|---|---|---|
| Kali Linux | `eth0` | `192.168.57.102/24` | [08 · Endereço do Kali](../images/08-kali-validacao-ip.webp) |
| Metasploitable 2 | `eth0` | `192.168.57.101/24` | [09 · Endereço do Metasploitable](../images/09-metasploitable-validacao-ip.png) |

As duas interfaces estavam ativas na rede local do laboratório. Os endereços foram atribuídos por DHCP e podem mudar. Essa conferência identifica as máquinas no momento da coleta. Os testes de conectividade anteriores estão em [Validação e evidências](02-validacao.md).

## Referência de tempo

O [inventário de logs](../images/10-inventario-logs.png) mostrou que o arquivo `/var/log/vsftpd.log` já existia e tinha 691 bytes. O relógio da VM ainda usava o fuso do leste dos Estados Unidos. Antes de comparar os eventos, conferi a hora local e a hora UTC nas três máquinas.

| Sistema | Hora local observada | UTC observado | Deslocamento |
|---|---|---|---|
| Ubuntu físico | 10h50 | 13h50 | UTC−3 |
| Kali Linux | 10h50 | 13h50 | UTC−3 |
| Metasploitable 2 antes do ajuste | 08h51 | 13h51 | UTC−5 |
| Metasploitable 2 com `America/Sao_Paulo` | 11h54 | 13h54 | UTC−2 |
| Metasploitable 2 com `Etc/GMT+3` | 10h57 | 13h57 | UTC−3 |

As leituras foram feitas em sequência. A configuração `America/Sao_Paulo` da VM antiga aplicou [horário de verão](../images/recuperacao-boot/01-horario-verao.png). Escolhi o deslocamento fixo `Etc/GMT+3` e confirmei a diferença de três horas em relação ao UTC.

![11 · Hora local e UTC após a alteração do fuso](../images/11-correcao-fuso-horario.png)

O ajuste corrigiu a exibição da hora local. As leituras não comprovam sincronização automática dos relógios. Como o trecho histórico não informa o fuso de cada evento, mantive os horários de 2012 como aparecem no arquivo.

## Leitura do histórico

![12 · Conteúdo do vsftpd.log antes das atividades do cenário](../images/12-vsftpd-log-original.png)

| Evento | Ocorrências | Origem registrada |
|---|---:|---|
| `CONNECT` | 7 | 5 de `127.0.0.1` e 2 de `172.16.123.1` |
| `FAIL LOGIN` | 1 | `127.0.0.1` |
| `OK LOGIN` | 2 | `127.0.0.1` |

Contei cada registro uma vez, inclusive a falha que ocupa duas linhas na tela. Das dez entradas, três registram um resultado de autenticação. Uma conexão por si só não indica tentativa de senha.

Os três resultados vieram da própria máquina, identificada pelo endereço de loopback `127.0.0.1`. A falha e os sucessos mencionam contas diferentes. O trecho não sustenta a conclusão de que houve força bruta nem permite atribuir esses eventos ao Kali atual.

## Preservação e conferência

Criei uma cópia em `/root/backup-logs/vsftpd-original.log` para manter uma referência estável caso o serviço acrescentasse novas linhas ao arquivo ativo.

| Momento | Verificação | Resultado |
|---|---|---|
| Criação da cópia | [13 · SHA-256 do arquivo ativo e da cópia](../images/13-integridade-sha256.png) | Os dois valores coincidiram. |
| Conferência do diretório | [14 · Listagem do backup](../images/14-validacao-backup.png) | A cópia tinha 691 bytes e pertencia a `root`. |
| Após a recuperação do boot | [Nova leitura do SHA-256 da cópia](../images/recuperacao-boot/23-log-depois.png) | O valor permaneceu igual ao registrado na criação. |

A [falha de inicialização e a recuperação do sistema](04-recuperacao-boot-initramfs.md) ocorreram entre a criação da cópia e a última conferência. A comparação dos hashes indica que o conteúdo preservado permaneceu íntegro nesse intervalo. O arquivo ativo pode continuar recebendo eventos.

## Critério para a próxima análise

Para distinguir os novos eventos do histórico, vou registrar o início e o fim da coleta em UTC, conferir a referência de tempo usada pelo serviço e separar conexões, sucessos e falhas. Ao avaliar falhas repetidas, vou comparar horário, origem e conta antes de classificar a atividade.

[Voltar ao projeto](../README.md)
