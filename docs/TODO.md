# 📑 Plano de Expansão e Estabilização: Cluster Node-N

**Status Atual:** 5 Nós (Pi 3 1GB)  
**Meta:** Alta Disponibilidade + Storage Centralizado no NAS + Saúde Térmica

## 🟩 Checklist de Execução (Por Stack)

### [x] Backup (Kopia)
- [x] Instalação de novos HDs e configuração de RAID 1 no DNS-320L.
- [x] Atualização dos volumes das Stacks no Portainer (NFS/CIFS).
- [x] Configurar Kopia para ler a pasta do NAS onde está a cluster-data.
- [x] Agendar snapshots a cada 6 horas.
- [ ] Implementar regra 3-2-1: segundo repositório (Backblaze ou HD USB no NAS).

### [ ] Database (MariaDB)
- [x] Implementação de limits e reservations.
- [ ] Configuração de healthcheck.

### [ ] Proxy & Uptime
- [x] Implementação de limits e reservations em ambos.
- [ ] Corrigir comunicação com MariaDB.

### [ ] DNS (Pi-hole)
- [ ] Verificar configuração de Pi-hole Primary e Secondary.
- [ ] Confirmar que ambos os Pi-hole estão funcionando corretamente.
- [ ] Testar failover entre instâncias de Pi-hole.

### [ ] IoT (Home Assistant + Mosquitto MQTT)
- [x] Implementação de limits e reservations.
- [ ] Configuração de healthcheck no MQTT.
- [ ] Verificar persistência de tópicos MQTT.

### [ ] Monitor (Dozzle + Glances + cluster-monitor.service)
- [x] Implementação de limits e reservations.
- [x] Verificar se cluster-monitor.service está habilitado para boot automático.
- [x] Confirmar que thermistor I2C está funcionando.
- [x] Testar rampa térmica dos exaustores (fan_1 e fan_2).

### [x] Music (Navidrome)
- [x] Implementação de limits e reservations.

### [ ] Network (Nginx Proxy Manager + Cloudflare Tunnel)
- [x] Implementação de limits e reservations.
- [ ] Configuração de healthcheck no Nginx.

## 🛠️ Instruções Técnicas

### 1. Migração para o NAS (RAID 1)
O objetivo é que nenhum Pi guarde dados essenciais no cartão SD.

**Como fazer:**
1. Formate os HDs novos no D-Link como RAID 1.
2. Crie um compartilhamento SMB/CIFS chamado cluster-data.
3. No Master, use o comando `rsync -avz /home/pi/cluster-data/ /caminho/do/nas/` para mover os dados mantendo permissões.
4. No Portainer, altere os volumes das Stacks de local para o driver cifs, apontando para o IP do NAS (`<IP_DO_NAS>`).

### 2. Blindagem de Memória (Limits)
Evita que o Pi 3 trave quando o Navidrome consumir muita RAM.

**Como fazer:** No Editor de Stacks do Portainer, insira o bloco abaixo dentro de cada serviço:

```yaml
deploy:
  resources:
    limits:
      memory: 450M  # Teto máximo
    reservations:
      memory: 128M  # Reserva mínima
```

### 3. Renomeação Genérica dos Nós
Transformar o cluster em uma infraestrutura profissional.

**Como fazer (sequência segura):**

No nó worker: `docker swarm leave`.  
No nó Linux: `sudo hostnamectl set-hostname pi-node-2`.  
Reinicie e execute o join novamente no cluster.

**Dica:** use labels (`docker node update --label-add workload=medium pi-node-1`) em vez de nomes fixos nos YAMLs.

### 4. Estratégia de Backup (Kopia)
O Kopia deve ser o seu "seguro de vida".

**Como fazer:**

- Configure o Kopia para ler a pasta do NAS onde está a cluster-data.
- Agende snapshots a cada 6 horas.
- Regra 3-2-1: Configure um segundo repositório (ex: Backblaze ou um HD USB na porta do NAS) para ter uma cópia fora do sistema principal.

## 🧭 Roadmap

### Fase 2
- [x] Migração completa para NFS/CIFS
- [x] Centralização de volumes
- [ ] Configuração de políticas e snapshots automáticos no Kopia

---

