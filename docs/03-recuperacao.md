[Início](../README.md) · [Ambiente](01-ambiente.md) · [Validação](02-validacao.md)

# Diagnóstico e recuperação

## Por que a primeira VM não abriu?

O VirtualBox retornou `VERR_FILE_NOT_FOUND` ao salvar as configurações. Comparei a localização dos arquivos extraídos com os campos `Config file` e `Storage Controllers` da VM. A pasta esperada para o arquivo .vbox estava ausente e o disco associado era um VDI diferente do VMDK extraído.

Consultei o inventário pelo terminal do Ubuntu.

```bash
VBoxManage list vms
VBoxManage list hdds
VBoxManage showvminfo "Metasploitable2-BruteForce"
```

A VM passou a aparecer como `<inaccessible>`. Como o nome deixou de funcionar, comparei o UUID com o registro anterior. Removi somente o registro da VM correspondente com `unregistervm`, sem a opção de apagar arquivos. As três outras VMs continuaram listadas.

## Como validei o disco correto?

A primeira consulta a `showmediuminfo` indicou divergência entre o UUID da mídia e o do registro. A tentativa de fechar o registro pelo UUID falhou. Usei o caminho absoluto do VMDK com `closemedium disk`, sem exclusão, e consultei novamente a mídia.

```bash
disco="$HOME/Documentos/MVs/metasploitable-linux-2.0.0/Metasploitable2-Linux/Metasploitable.vmdk"
VBoxManage showmediuminfo disk "$disco"
```

O estado passou a `created`, com formato VMDK e capacidade de 8.192 MB. O comando `openmedium` sugerido durante o diagnóstico foi rejeitado pelo VBoxManage 7.2.10 e não fez parte da solução.

Recriei a VM em uma pasta própria, mantive o VMDK no diretório de extração e conferi a associação na controladora IDE. A inicialização até o login confirmou que o disco continha o sistema esperado. Não foi necessário converter a imagem. Como a VM usa o VMDK diretamente, o ZIP de instalação deve ser guardado separadamente.

## Como recuperei o controle do teclado?

O teclado físico não tinha Ctrl direito. Nas preferências globais, configurei a tecla Host como Shift esquerdo + Ctrl esquerdo. O alerta que impedia salvar indicava uma pasta padrão ausente. Selecionei a pasta existente `~/Documentos/MVs` e o botão OK voltou a ficar disponível.

## Pontos de restauração

| Máquina | Snapshot | Quando usar |
|---|---|---|
| Kali-BruteForce | 01 - Kali Linux - Ambiente Base | Revisitar a instalação anterior à configuração Host-only |
| Kali-BruteForce | 02 - Kali Linux - Rede Host-only Configurada | Retomar o laboratório com o adaptador configurado |
| Metasploitable2-BruteForce | 01 - Metasploitable 2 - Ambiente Base | Voltar ao estado após os testes de conectividade |

![VirtualBox com os dois snapshots do Kali e a referência ao snapshot do Metasploitable](../images/07-snapshots.webp)

Para retomar o trabalho normalmente, basta iniciar as VMs. Se for preciso desfazer alterações, primeiro salve os arquivos que deseja manter fora das VMs. Para voltar à configuração validada, use o ponto 02 do Kali e o 01 do Metasploitable. Confira a rede do hospedeiro, os adaptadores e as concessões DHCP novamente. Os snapshots foram registrados, mas a restauração não foi testada.
