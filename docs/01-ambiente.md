[Início](../README.md) · [Validação](02-validacao.md) · [Recuperação](03-recuperacao.md)

# Ambiente e configuração

## Inventário

| Componente | Configuração observada |
|---|---|
| Hospedeiro | Ubuntu, Oracle VirtualBox 7.2.10 |
| Kali-BruteForce | Kali GNU/Linux Rolling 2026.4, Xfce, disco VDI de 25.600 MiB |
| Metasploitable2-BruteForce | Perfil Ubuntu 32 bits, BIOS, PAE, 1 CPU, 1.024 MB de RAM |
| Disco do Metasploitable | Metasploitable.vmdk de 8 GiB virtuais, IDE PIIX4, porta 0, unidade 0 |

Instalei o Kali com Xfce e selecionei os pacotes necessários separadamente. Conferi o sistema e a lista de pacotes pelo terminal.

```bash
cat /etc/os-release
dpkg -l medusa nmap wireshark ftp smbclient firefox-esr git
```

| Pacote | Versão exibida pelo dpkg |
|---|---|
| firefox-esr | 153.8.0esr-2 |
| ftp | 20260211-4 |
| git | 1:2.53.0-1 |
| medusa | 2.3-3 |
| nmap | 7.991+dfsg-1kali1 |
| smbclient | 2:4.25.2+dfsg-1 |
| wireshark | 4.6.10-1 |

Os sete pacotes aparecem com estado `ii`. O pacote `ftp` é de transição para o cliente tnftp. A versão registrada acima é a do pacote de transição.

[Pacotes instalados](../images/01-pacotes.webp) · [Versão do Kali e diretórios](../images/02-sistema.webp)

## Disco e rede no Ubuntu

Criei a VM do Metasploitable com a rede inicialmente desativada. Conectei o disco extraído do ZIP à controladora IDE e confirmei o caminho em `Storage Controllers`. O diagnóstico da tentativa anterior está no [registro de recuperação](03-recuperacao.md).

A rede doméstica utilizava 192.168.15.0/24. Já havia uma configuração DHCP para 192.168.56.0/24. Para o novo projeto, usei a interface vboxnet1 em 192.168.57.0/24.

| Parâmetro | Valor |
|---|---|
| Interface do Ubuntu | 192.168.57.1 |
| Máscara | 255.255.255.0 |
| Servidor DHCP | 192.168.57.100 |
| Intervalo de concessão | 192.168.57.101 a 192.168.57.254 |

### Registro dos comandos de configuração

Estes comandos já foram aplicados no Ubuntu com as VMs desligadas. O bloco pressupõe que vboxnet1 exista e ainda não tenha servidor DHCP. Para conferir o ambiente existente, use apenas o bloco de consulta abaixo.

```bash
VBoxManage dhcpserver add --interface=vboxnet1 \
  --server-ip=192.168.57.100 --netmask=255.255.255.0 \
  --lower-ip=192.168.57.101 --upper-ip=192.168.57.254 --enable

VBoxManage modifyvm "Kali-BruteForce" \
  --nic1=hostonly --host-only-adapter1=vboxnet1 --cable-connected1=on
VBoxManage modifyvm "Metasploitable2-BruteForce" \
  --nic1=hostonly --host-only-adapter1=vboxnet1 --cable-connected1=on
```

### Consultas de conferência

```bash
ip -4 route
VBoxManage list hostonlyifs
VBoxManage list dhcpservers
VBoxManage showvminfo "Kali-BruteForce" | grep "^NIC"
VBoxManage showvminfo "Metasploitable2-BruteForce" | grep "^NIC"
```

Nas duas VMs, a primeira interface apontava para vboxnet1 com o cabo conectado. As interfaces 2 a 8 estavam desativadas. O servidor DHCP de vboxnet1 aparecia habilitado.
