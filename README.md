# 🧠 Raspberry Pi Swarm Cluster

Cluster doméstico baseado em Raspberry Pi 3 B+ utilizando Docker Swarm para automação residencial, monitoramento, serviços multimídia, DNS local, backups e infraestrutura self-hosted.

---

# 📦 Hardware

## Cluster Nodes

| Node      | Hardware              | Função                              |
| --------- | --------------------- | ----------------------------------- |
| pi-node-1 | Raspberry Pi 3 B+ 1GB | Infraestrutura / Proxy / Management |
| pi-node-2 | Raspberry Pi 3 B+ 1GB | IoT / Home Assistant                |
| pi-node-3 | Raspberry Pi 3 B+ 1GB | Media Services                      |
| pi-node-4 | Raspberry Pi 3 B+ 1GB | Databases                           |
| pi-node-5 | Raspberry Pi 3 B+ 1GB | Backup Services                     |

---

# 🖥️ Stack Tecnológica

* Docker Swarm
* Portainer
* Nginx Proxy Manager
* Cloudflare Tunnel
* Home Assistant
* Mosquitto MQTT
* Pi-hole
* Navidrome
* MariaDB
* Kopia
* Glances
* Dozzle
* Uptime Kuma

---

# 🌐 Portas Expostas

Nenhuma porta pública está em conflito entre as stacks atuais.

| Stacks | Porta pública | Modo | Observação |
| ------ | ------------- | ---- | ---------- |
| backup | 51515 | host | Kopia server |
| database | 8082 | host | Adminer |
| dns | 53 TCP / 53 UDP / 8081 | host | Pi-hole DNS / web UI |
| iot | 1883 / 8123 | host | Mosquitto / Home Assistant |
| monitor | 9999 / 61208 / 8088 | host / host / ingress | Dozzle / Glances / Visualizer |
| music | 4533 | ingress | Navidrome |
| proxy | 80 / 81 / 443 | host | Nginx Proxy Manager |
| uptime | 3001 | ingress | Uptime Kuma |

---

# 🗂️ Estrutura do Repositório

```text
pi-cluster/
│
├── stacks/
│   ├── backup.yaml
│   ├── database.yaml
│   ├── dns.yaml
│   ├── iot.yaml
│   ├── monitor.yaml
│   ├── music.yaml
│   ├── network.yaml
│   ├── proxy.yaml
│   └── uptime.yaml
│
├── env/
│   ├── backup.env
│   ├── backup.env.example
│   ├── database.env
│   ├── database.env.example
│   ├── dns.env
│   ├── dns.env.example
│   ├── iot.env
│   ├── iot.env.example
│   ├── monitor.env
│   ├── monitor.env.example
│   ├── music.env
│   ├── music.env.example
│   ├── network.env
│   ├── network.env.example
│   ├── proxy.env
│   ├── proxy.env.example
│   ├── uptime.env
│   └── uptime.env.example
│
├── docs/
│   ├── architecture.md
│   ├── backup-strategy.md
│   ├── node-labels.md
│   └── disaster-recovery.md
│
└── README.md
```

---

# 🧩 Arquitetura do Cluster

## 📌 Node Roles

### 🟦 pi-node-1 (Infrastructure)

Serviços:

* Portainer
* Nginx Proxy Manager
* Cloudflare Tunnel
* Uptime Kuma
* Glances
* Dozzle

Labels:

```bash
docker node update --label-add workload=medium pi-node-1
docker node update --label-add role_proxy=true pi-node-1
docker node update --label-add role_management=true pi-node-1
docker node update --label-add role_monitoring=true pi-node-1
```

---

### 🟩 pi-node-2 (IoT)

Serviços:

* Home Assistant
* Mosquitto
* Pi-hole

Labels:

```bash
docker node update --label-add workload=light pi-node-2
docker node update --label-add role_homeassistant=true pi-node-2
docker node update --label-add role_mqtt=true pi-node-2
docker node update --label-add role_dns=true pi-node-2
```

---

### 🟨 pi-node-3 (Media)

Serviços:

* Navidrome

Labels:

```bash
docker node update --label-add workload=medium pi-node-3
docker node update --label-add role_media=true pi-node-3
```

---

### 🟥 pi-node-4 (Database)

Serviços:

* MariaDB
* PostgreSQL (futuro)
* Redis (futuro)

Labels:

```bash
docker node update --label-add workload=heavy pi-node-4
docker node update --label-add role_database=true pi-node-4
```

---

### 🟪 pi-node-5 (Backup)

Serviços:

* Kopia
* Restic (futuro)

Labels:

```bash
docker node update --label-add workload=heavy pi-node-5
docker node update --label-add role_backup=true pi-node-5
```

---

# 📁 Armazenamento

## Estratégia

Nenhum dado crítico deve permanecer no cartão SD dos Raspberry Pis.

Toda persistência deve utilizar:

* NAS via NFS
* NAS via CIFS/SMB
* RAID 1 no servidor NAS

---

# 🧮 Estrutura de Volumes

## NFS

Usado para:

* Home Assistant
* Mosquitto
* Navidrome
* Databases

Exemplo:

```yaml
driver_opts:
  type: nfs
  o: addr=${NFS_SERVER},rw,nolock,soft,async
  device: ":${HA_CONFIG_PATH}"
```

---

## CIFS

Usado para:

* Backups Kopia
* Shares SMB do NAS

Exemplo:

```yaml
driver_opts:
  type: cifs
  o: credentials=${NAS_CREDENTIALS},vers=1.0,uid=1000,gid=1000,iocharset=utf8
  device: //${NAS_IP}/${NAS_SHARE}
```

---

# ⚙️ Padronização de Variáveis

Cada stack possui seu próprio `.env`.

---

## Exemplo — `env/global.env`

```env
TZ=America/Sao_Paulo
PUID=1000
PGID=1000
```

---

## Exemplo — `env/iot.env`

```env
NFS_SERVER=192.168.1.101

HA_CONFIG_PATH=/home/pi/cluster-data/homeassistant

MOSQUITTO_CONFIG_PATH=/home/pi/cluster-data/mosquitto/config
MOSQUITTO_DATA_PATH=/home/pi/cluster-data/mosquitto/data
MOSQUITTO_LOG_PATH=/home/pi/cluster-data/mosquitto/log
```

---

## Exemplo — `env/backup.env`

```env
CLUSTER_DATA_PATH=/home/pi/cluster-data

NAS_IP=192.168.1.100
NAS_SHARE=Backups
NAS_CREDENTIALS=/home/pi/cluster-data/.nascredentials

KOPIA_PASSWORD=CHANGE_ME
KOPIA_USER=admin
KOPIA_SERVER_PASSWORD=CHANGE_ME
```

---

# 🛡️ Estratégia de Memória

## zRAM

Todos os nós utilizam zRAM para evitar OOM Killer e reduzir escrita em SD cards.

Instalação:

```bash
sudo apt install zram-tools -y
```

---

## Configuração Recomendada

Arquivo:

```bash
/etc/default/zramswap
```

Configuração:

```bash
PERCENT=75
ALGO=zstd
```

---

## Desabilitar Swap em SD

```bash
sudo systemctl disable dphys-swapfile
sudo rm /var/swap
```

---

# 📊 Limites de Recursos

Todos os serviços devem possuir `limits` e `reservations`.

Exemplo:

```yaml
deploy:
  resources:
    limits:
      memory: 512M
    reservations:
      memory: 128M
```

---

# 🔍 Observabilidade

## Serviços de Monitoramento

| Serviço     | Função              |
| ----------- | ------------------- |
| Glances     | Métricas do host    |
| Dozzle      | Logs Docker         |
| Uptime Kuma | Monitoramento       |
| Portainer   | Gerenciamento Swarm |

---

# 📜 Logs Docker

## Configuração Recomendada

Arquivo:

```bash
/etc/docker/daemon.json
```

Conteúdo:

```json
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
```

Aplicar:

```bash
sudo systemctl restart docker
```

---

# 🔐 Segurança

## Boas práticas

* Nunca subir `.env` reais para GitHub
* Utilizar `.env.example`
* Utilizar senhas fortes
* Limitar exposição de portas
* Utilizar Cloudflare Tunnel
* Separar serviços críticos por labels

---

# ☁️ Estratégia de Backup

## Kopia

Objetivos:

* snapshots automáticos
* versionamento
* recuperação rápida
* backup centralizado

---

## Estratégia 3-2-1

| Regra     | Implementação               |
| --------- | --------------------------- |
| 3 cópias  | produção + NAS + externo    |
| 2 mídias  | NAS + armazenamento externo |
| 1 offsite | Backblaze/HD externo        |

---

# 🚀 Roadmap

## Fase 1 — Estabilidade

* [x] Docker Swarm
* [x] Portainer
* [x] zRAM
* [x] Labels
* [x] Limits/Reservations

---

## Fase 2 — Storage

* [x] NFS
* [x] CIFS
* [x] RAID 1 no NAS
* [ ] Migração completa para NFS/CIFS
* [ ] Centralização de volumes

---

## Fase 3 — Alta Disponibilidade

* [ ] Adicionar 3 novos Pis
* [ ] 3 Managers
* [ ] Redistribuição de serviços
* [ ] Healthchecks

---

## Fase 4 — Expansão

* [ ] Zigbee2MQTT
* [ ] ESPHome
* [ ] PostgreSQL
* [ ] Grafana
* [ ] Prometheus

---

# 📌 Filosofia do Projeto

Este cluster foi projetado com foco em:

* baixo consumo energético
* alta resiliência
* modularidade
* self-hosting
* automação residencial
* observabilidade
* escalabilidade horizontal
* baixo custo
* redução de escrita em SD cards

---

# 🧠 Aprendizados

* Raspberry Pi 3 ainda é extremamente capaz com otimizações corretas
* zRAM é essencial em ambientes de 1GB RAM
* labels do Swarm facilitam muito manutenção
* Home Assistant requer host networking
* storage centralizado simplifica recuperação
* limits/reservations evitam colapsos do cluster

---

# 📄 Licença

Projeto pessoal de estudos e self-hosting.
