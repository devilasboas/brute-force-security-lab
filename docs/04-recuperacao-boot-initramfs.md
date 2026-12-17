# Como recuperei o boot do Metasploitable 2

**17 de dezembro de 2026 · VirtualBox · Ubuntu 8.04 · Kernel 2.6.24-16-server**

Ao ajustar o teclado para ABNT2, vi um aviso durante a geração do `initramfs`. Na reinicialização, o sistema parou antes de montar a partição raiz. Para recuperar a VM, testei a imagem anterior pelo GRUB, preservei a imagem com falha e restaurei a versão que funcionou. A VM voltou a iniciar automaticamente e o teclado continuou em português.

[Diagnóstico](#diagnóstico) · [Recuperação](#recuperação) · [Validação](#validação)

## O que eu precisava preservar

Antes de analisar os registros de FTP, conferi os horários das máquinas. A VM aplicou [horário de verão a São Paulo](../images/recuperacao-boot/01-horario-verao.png) e exibiu 11h54 para 13h54 UTC. Ajustei o sistema para [`Etc/GMT+3`](../images/recuperacao-boot/02-fuso-fixo.png), um deslocamento fixo de três horas atrás de UTC. Esse ajuste vale para a data da coleta e não corrige os horários já gravados nos logs.

Também [copiei o registro original e comparei os hashes SHA-256](../images/recuperacao-boot/03-log-antes.png). Assim, mesmo que o serviço acrescentasse eventos ao arquivo ativo, eu teria uma referência para conferir depois da recuperação.

## Diagnóstico

Os símbolos que eu digitava no console saíam trocados. Ao reconfigurar o `console-setup`, a aplicação do mapa de teclado terminou com sucesso. Na etapa seguinte, o processo que preparava a imagem de inicialização tentou copiar uma regra ausente.

![Aviso durante a geração do initramfs indicando a ausência de 60-persistent-storage.rules](../images/recuperacao-boot/04-aviso-udev.png)

Confira a [configuração ABNT2 e as duas imagens em /boot](../images/recuperacao-boot/05-teclado-imagens.png) e a [listagem das regras do udev](../images/recuperacao-boot/06-regras-udev.png).

O `initramfs` é o ambiente temporário que o Linux usa para localizar e montar o sistema de arquivos raiz. Nesta VM, [a partição de boot ficava em /dev/sda1](../images/recuperacao-boot/07-particoes.png) e [o kernel procurava a raiz em um volume lógico](../images/recuperacao-boot/08-raiz-lvm.png). Isso explica por que o GRUB conseguia carregar o kernel mesmo quando o Linux não conseguia acessar a raiz.

### O que diferenciava as imagens?

| Verificação | Imagem regenerada | Backup de 2012 |
|---|---|---|
| Tamanho aproximado | 7,5 MB | 7,6 MB |
| [Teste de integridade gzip](../images/recuperacao-boot/09-teste-gzip.png) | Passou | Passou |
| Script do LVM, executável e módulo dm-mod | Presentes | Presentes |
| Regras 60-persistent-storage e 61-persistent-storage-edd | Ausentes | Presentes |
| Resultado do boot | Shell de emergência | Sistema iniciado |

![Listagem filtrada das duas imagens com os componentes LVM e as regras de armazenamento](../images/recuperacao-boot/10-conteudo-initramfs.png)

O teste com `gzip -t` verificou a integridade dos dados compactados. As duas imagens passaram, mas só uma permitiu iniciar o sistema. A comparação com `cpio -t` revelou diferenças de conteúdo que o teste de compressão não detecta.

### Falha observada

Registrei o [snapshot 02 antes do teste](../images/recuperacao-boot/11-snapshot-02.webp). Ao reiniciar, o Linux informou que não encontrava `/dev/mapper/metasploitable-root` e abriu o shell do BusyBox.

![Erro ao localizar o volume raiz e prompt de emergência do initramfs](../images/recuperacao-boot/12-falha-boot.png)

Preservei o estado da falha no snapshot 03. A [árvore de snapshots](../images/recuperacao-boot/13-snapshots.webp) mostra o retorno ao ponto 02. Como esse ponto já continha a imagem regenerada, ainda era necessário testar a inicialização a partir do disco.

## Recuperação

### Primeiro teste sem alterar a configuração do GRUB

Na [entrada normal do GRUB](../images/recuperacao-boot/14-grub-original.png), mantive o kernel e o parâmetro de raiz. Editei apenas a linha `initrd` para carregar `/initrd.img-2.6.24-16-server.bak` naquela inicialização. O caminho começa em `/` porque o GRUB já estava lendo a partição de boot.

![Entrada temporária do GRUB apontando para o backup com extensão .bak](../images/recuperacao-boot/15-grub-backup.png)

A VM chegou à tela de login. Antes de alterar o arquivo principal, [conferi o espaço em /boot](../images/recuperacao-boot/16-espaco-boot.png). Havia 192 MB disponíveis para preservar a imagem problemática e preparar a restauração.

### Restauração e verificação

1. Copiei a imagem regenerada para um arquivo com o sufixo `.falha` e comparei os hashes.
2. Copiei o backup funcional para um arquivo temporário na mesma partição. Usei `cmp` para comparar os arquivos byte a byte e condicionei a substituição com `mv` ao sucesso da comparação.
3. Executei `sync`, conferi os hashes novamente e reiniciei a VM sem editar o GRUB.

| Arquivo | [SHA-256 antes](../images/recuperacao-boot/17-hashes-antes.png) | [SHA-256 depois](../images/recuperacao-boot/18-hashes-depois.png) |
|---|---|---|
| Imagem principal | `01d959cb…` | `65c65029…` |
| Cópia funcional `.bak` | `65c65029…` | `65c65029…` |
| Cópia preservada `.falha` | `01d959cb…` | `01d959cb…` |

Os prefixos facilitam a leitura. As capturas contêm os valores completos. Apenas o arquivo principal mudou de conteúdo.

## Validação

Após o boot automático, entrei no sistema e repeti as verificações do ambiente.

| Evidência | Resultado observado |
|---|---|
| [Kernel e tempo de atividade](../images/recuperacao-boot/19-kernel-uptime.png) | Kernel 2.6.24-16-server, com três minutos de atividade |
| [Teclado e digitação](../images/recuperacao-boot/20-teclado.png) | Modelo ABNT2, layout brasileiro, cedilha e símbolos digitados corretamente |
| [Relógio local e UTC](../images/recuperacao-boot/21-horario.png) | 12h30 local e 15h30 UTC, com o fuso fixo preservado |
| [Interface eth0](../images/recuperacao-boot/22-interface.png) | Ativa com 192.168.57.101/24 e sem erros de transmissão ou recepção nos contadores |
| [Backup do log após a recuperação](../images/recuperacao-boot/23-log-depois.png) | SHA-256 igual ao [valor registrado antes da falha](../images/recuperacao-boot/03-log-antes.png) |

A verificação de rede cobre a configuração local. A conectividade entre as VMs foi medida [na primeira fase](02-validacao.md). A comparação do log diz respeito à cópia preservada em `/root/backup-logs/vsftpd-original.log`.

## O que ficou em aberto

A ausência das regras do udev é uma hipótese para a falha. Como substituí a imagem inteira, o teste não isolou o efeito dessas regras. Uma nova geração do `initramfs` pode reproduzir o problema. Para investigar, eu usaria um clone da VM e manteria a imagem funcional disponível para recuperação.

A principal mudança no meu procedimento é criar um ponto de restauração **antes** de reconfigurar pacotes que possam alterar o boot. Depois da mudança, vou validar uma inicialização completa a partir do disco antes de considerar o ambiente recuperado.
