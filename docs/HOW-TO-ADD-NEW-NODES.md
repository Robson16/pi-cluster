# Como Adicionar um Novo Nó Pi ao Cluster

## Introdução

Este tutorial passo a passo guia você através do processo de adicionar um novo nó Raspberry Pi a um cluster existente. Assumimos que o cluster já está configurado com uma arquitetura centralizada, incluindo volume NFS no master, Mosquitto em um nó dedicado e High Availability (HA) configurado.

### Pré-requisitos

- Um Raspberry Pi novo com sistema operacional Raspberry Pi OS instalado.
- Acesso SSH ao cluster existente.
- Conhecimento básico de comandos Linux e Docker.

## Fase 1: Configuração do Sistema Operacional

Antes de integrar o novo Pi ao cluster, configure o sistema operacional básico.

### Definir o Hostname

1. Execute o comando `sudo raspi-config` no novo nó.
2. Navegue para **System Options > Hostname**.
3. Defina um nome único para o nó (exemplo: `pi-node-3`).
4. Reinicie o Pi: `sudo reboot`.

### Fixar o Endereço IP

Configure um IP fixo no roteador ou diretamente no Pi:

1. Edite o arquivo `/etc/dhcpcd.conf`:
   ```bash
   sudo nano /etc/dhcpcd.conf
   ```
2. Adicione as seguintes linhas (ajuste conforme sua rede):
   ```
   interface eth0
   static ip_address=192.168.1.103/24
   static routers=192.168.1.1
   static domain_name_servers=192.168.1.1
   ```
3. Reinicie o serviço de rede: `sudo systemctl restart dhcpcd`.

## Fase 2: Instalação do Docker e Ingresso no Cluster

Integre o novo nó ao cluster Docker Swarm.

### Instalar o Docker

No novo nó, execute:

```bash
curl -sSL https://get.docker.com | sh
sudo usermod -aG docker pi
```

Deslogue e logue novamente no SSH para aplicar as mudanças.

### Obter o Token de Ingresso

No nó master, execute:

```bash
docker swarm join-token worker
```

Copie o comando gerado (exemplo: `docker swarm join --token SWMTKN-1-... 192.168.1.101:2377`).

### Juntar-se ao Swarm

No novo nó, execute o comando copiado. Você deve ver: "This node joined a swarm as a worker."

## Fase 3: Configuração de Segurança (Firewall UFW)

Configure o firewall para permitir comunicação interna do Swarm e proteger o acesso externo.

### Instalar e Configurar o UFW

Execute estes comandos no novo nó para configurar o firewall com todas as regras necessárias:

```bash
sudo apt update && sudo apt install ufw -y

# Configurar padrões
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw default deny routed

# Ativar logging
sudo ufw logging on
sudo ufw logging low

# Regras de entrada (Incoming)
sudo ufw allow 22/tcp                    # SSH
sudo ufw allow 2377/tcp                  # Gerenciamento do cluster Docker Swarm
sudo ufw allow 7946/tcp                  # Comunicação entre nós Swarm
sudo ufw allow 7946/udp                  # Comunicação entre nós Swarm
sudo ufw allow 4789/udp                  # Tráfego de rede overlay Swarm
sudo ufw allow 80/tcp                    # HTTP
sudo ufw allow 443/tcp                   # HTTPS
sudo ufw allow 8123/tcp                  # Home Assistant
sudo ufw allow 4533/tcp                  # Serviço adicional
sudo ufw allow 1883/tcp                  # Mosquitto MQTT
sudo ufw allow 3001/tcp                  # Serviço adicional
sudo ufw allow 9000/tcp                  # Serviço adicional
sudo ufw allow 8080/tcp                  # Serviço adicional
sudo ufw allow 445/tcp                   # Samba/SMB
sudo ufw allow 137,138/udp               # NetBIOS
sudo ufw allow 139/tcp                   # NetBIOS
sudo ufw allow 61208/tcp                 # Serviço adicional

# Permitir tráfego da rede local
sudo ufw allow from 192.168.1.0/24
sudo ufw allow from 192.168.1.116
sudo ufw allow from 192.168.1.115
sudo ufw allow from 127.0.0.1

# Regras de saída (Outgoing)
sudo ufw allow out to 192.168.1.101
sudo ufw allow out to 192.168.1.0/24 port 8266
sudo ufw allow out to 192.168.1.0/24 port 6053
sudo ufw allow out to 192.168.1.0/24
sudo ufw allow out to 192.168.1.116
sudo ufw allow out to 192.168.1.115

# Ativar o firewall
sudo ufw enable

# Verificar status (opcional)
sudo ufw status verbose
```
```

## Fase 4: Instalação do Keepalived para IP Virtual (Opcional)

Se o novo nó precisar participar da HA para serviços como Mosquitto, configure o Keepalived.

### Instalar o Keepalived

```bash
sudo apt update
sudo apt install keepalived -y
```

### Configurar o Keepalived

Edite `/etc/keepalived/keepalived.conf`:

```conf
vrrp_instance VI_1 {
    state BACKUP
    interface eth0
    virtual_router_id 51
    priority 100  # Ajuste a prioridade (maior para master)
    advert_int 1
    authentication {
        auth_type PASS
        auth_pass senha_segura
    }
    virtual_ipaddress {
        192.168.1.250
    }
}
```

Reinicie o serviço:

```bash
sudo systemctl restart keepalived
sudo systemctl enable keepalived
```

Certifique-se de que apenas um nó tenha `state MASTER` e prioridades adequadas para failover.

## Fase 5: Configuração do Monitoramento Físico (Opcional)

Configure monitoramento ambiental via MQTT.

### Instalar Ferramentas Básicas

```bash
sudo apt update
sudo apt install python3-venv python3-pip -y
```

### Criar Ambiente Virtual e Instalar Bibliotecas

```bash
mkdir -p /home/pi/cluster_monitor
cd /home/pi/cluster_monitor
python3 -m venv venv
source venv/bin/activate
pip install paho-mqtt bmp280 smbus2 gpiozero
deactivate
```

### Criar o Script de Monitoramento

Edite `/home/pi/cluster_monitor/monitor.py` com o script Python. Ajuste o broker MQTT para o IP VIP (192.168.1.250) e tópicos para o novo nó (exemplo: `homeassistant/sensor/cluster_node_03/...`).

### Criar Serviço Systemd

Edite `/etc/systemd/system/cluster-monitor.service`:

```ini
[Unit]
Description=Cluster Environmental Monitor (Node 03)
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/cluster_monitor
ExecStart=/home/pi/cluster_monitor/venv/bin/python /home/pi/cluster_monitor/monitor.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Ative e inicie:

```bash
sudo systemctl daemon-reload
sudo systemctl enable cluster-monitor.service
sudo systemctl start cluster-monitor.service
```

## Fase 6: Integração com o Home Assistant

Configure o Home Assistant para reconhecer o novo nó.

### Editar a Configuração

No nó master, edite `/home/pi/cluster-data/homeassistant/configuration.yaml`. Adicione blocos para sensores e switches, ajustando nomes e tópicos (exemplo: `node_03`).

Exemplo:

```yaml
mqtt:
  - name: "Cluster Node 03 Temperature"
    state_topic: "homeassistant/sensor/cluster_node_03/temperature"
    unit_of_measurement: "°C"
    device_class: temperature
```

### Recarregar Configuração

No painel web do Home Assistant:

1. Vá para **Ferramentas de Desenvolvedor > YAML**.
2. Clique em **Verificar Configuração**.
3. Clique em **Recarregar Entidades MQTT**.

## Conclusão

Após seguir estes passos, o novo nó estará integrado ao cluster. Verifique o status com `docker node ls` no master e monitore os logs para garantir que tudo esteja funcionando corretamente. Se encontrar problemas, consulte os logs dos serviços relevantes.

### Adicionar à Dashboard

Edite a dashboard e adicione cartões para os novos sensores (exemplo: `sensor.cluster_node_03_temperature`) e switches (exemplo: `switch.cluster_node_03_exaustor_1`).

Fase 5: Ajustes de Conectividade e Redes
Diferente de serviços web comuns, aprendemos que para o Home Assistant e Mosquitto serem estáveis no Pi, eles devem usar a rede host.

Regras de Ouro para o Novo Nó:
Rede Host: No seu arquivo iot.yml, garanta que o serviço use network_mode: host ou mapeamento de portas com mode: host. Isso evita que o container se perca na rede virtual do Docker.

Configuração do Cloudflare: Se o Home Assistant for movido para este novo nó, o destino no túnel da Cloudflare deve ser alterado para o IP fixo dele (Ex: [http://192.168.1.103:8123](http://192.168.1.103:8123)) e não o nome do container.

Broker MQTT: No Home Assistant, aponte o Broker MQTT para o IP VIP 192.168.1.250 ou para o IP fixo do nó onde o Mosquitto está rodando. O nome mosquitto não resolverá se os containers estiverem em rede host.

Fase 6: Monitoramento Físico e Sensores
(Mantenha os passos de Script Python e Systemd conforme sua versão anterior)

Fase 7: Integração com o Home Assistant
Verificação de Latência (NFS)
Se o novo nó estiver usando volumes NFS do Master, a primeira inicialização será lenta devido ao processo de permissões do Python.

Dica: Use o comando docker service logs -f [nome_do_serviço] para acompanhar. Se ele parar em "fixing python package permissions", não reinicie; apenas aguarde o término do processo via rede.

Adicionar à Dashboard
(Mantenha os passos de edição do YAML e Dashboard conforme sua versão anterior)

Check-list de Sucesso:
[ ] O nó aparece como Ready no docker node ls do Master?

[ ] O Firewall está ativo e permitindo a porta 2049 (NFS)?

[ ] O Home Assistant consegue "pingar" o IP do novo nó?

[ ] O túnel da Cloudflare foi atualizado com o novo IP de destino?

Tutorial atualizado em 02 de Maio de 2026.

O Home Assistant já terminou de carregar as entidades agora que a rede está estável?