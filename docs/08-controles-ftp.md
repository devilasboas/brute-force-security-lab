# Cenário 01 — Prevenção, detecção e resposta em serviços de transferência de arquivos

**Conclusão do laboratório.** A análise histórica encontrou uma falha isolada. O exercício em Python produziu três alertas em duas sequências fictícias. Eu priorizaria a revisão do sucesso após falhas e manteria a regra em modo de observação até medir os falsos positivos.

## O que as evidências sustentam

| Fonte | Resultado | Limite da conclusão |
|---|---|---|
| [Preservação dos logs](05-preparacao-logs-ftp.md) | O SHA-256 da cópia permaneceu igual após a recuperação da VM. | O hash permite comparar o conteúdo entre coletas. A origem e a completude do histórico continuam em aberto. |
| [Auditoria do FTP](06-auditoria-ftp.md) | Entre dez registros de 2012, havia sete conexões, uma falha e dois sucessos em outra conta. | A falha isolada não demonstra força bruta. A busca no auth.log atual não confirmou os eventos antigos. |
| [Analisador em Python](07-deteccao-ftp.md) | Os 10 testes passaram. Os 14 eventos sintéticos geraram dois alertas médios e um alto. | O programa lê um CSV preparado. A coleta de eventos novos do serviço e a eficácia em produção ainda precisam de validação. |

## Controles propostos para um ambiente real

As prioridades abaixo são recomendações. Mantive a VM do laboratório sem alterações nesta etapa.

| Prioridade | Ação proposta | Como verificar |
|---|---|---|
| 1. Proteger o transporte | Retirar o FTP sem criptografia. Se a transferência for necessária, avaliar SFTP sobre SSH ou FTPS com TLS obrigatório nos canais de controle e de dados. | Revisar a configuração do servidor e dos clientes, a validação da identidade do servidor e a política que impede conexões sem proteção. |
| 2. Restringir acessos | Limitar a rede às origens autorizadas. Usar contas individuais, acesso mínimo por diretório e autenticação multifator quando compatível. | Comparar a lista de contas, origens e permissões com as autorizações dos responsáveis. |
| 3. Reduzir tentativas repetidas | Aplicar espera progressiva por conta e acompanhar também a origem. Prever recuperação de acesso para evitar bloqueios indevidos. | Medir bloqueios legítimos, chamados de suporte e reincidência de falhas antes de ampliar a política. |
| 4. Tornar os logs comparáveis | Centralizar horário com fuso explícito, serviço, conta, origem e resultado. Restringir leitura e retenção. Excluir senhas e tokens. | Conferir se o registro local e o central identificam o mesmo evento autorizado, com horário coerente e sem segredos. |

## Como eu faria a triagem

**Prioridade alta — conta_c.** Às 10h01min25s UTC, a terceira falha gerou o primeiro alerta. Dez segundos depois, o sucesso na mesma conta e origem elevou a prioridade. Eu reuniria os dois alertas em um único caso, confirmaria o acesso com o titular por um canal confiável e revisaria as ações da sessão. O sucesso anterior às 10h01min15s veio de outro IP.

**Prioridade média — conta_e.** Três falhas ocorreram em exatamente 60 segundos. Eu verificaria se havia uma tarefa agendada com credencial desatualizada e se o padrão continuou. A amostra termina no terceiro erro, por isso o desfecho é desconhecido.

**Se houver indícios de acesso indevido**, preservar os registros, identificar o alcance e acionar o responsável pela resposta. Conforme a autorização e o risco, encerrar sessões suspeitas, restringir a conta, renovar credenciais e verificar se houve leitura ou alteração indevida de arquivos. Registrar a justificativa, a recuperação do acesso legítimo e o resultado do monitoramento posterior.

## Antes de automatizar bloqueios

O limiar de três falhas em 60 segundos foi escolhido para o exercício. A regra separa cada combinação de IP e conta. Ela pode perder eventos distribuídos entre origens e gerar alertas por erro de digitação. Eu compararia também os totais por conta entre origens e por origem entre contas.

Para avaliar a regra, registraria quantos casos foram revisados, quantos eram legítimos e quantos permaneceram inconclusivos. Contaria uma sequência que mudou de prioridade apenas uma vez. A amostra sintética não permite estimar a taxa de falsos positivos em produção.

## Referências

- [RFC 2577 — FTP Security Considerations](https://www.rfc-editor.org/rfc/rfc2577.html)
- [OWASP — Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [OWASP — Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

[Voltar ao projeto](../README.md)
