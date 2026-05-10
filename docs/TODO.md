# 📑 Plano de Expansão e Estabilização: Cluster Node-N

**Status Atual:** 2 Nós (Pi 3 1GB)  
**Meta:** 5 Nós (Alta Disponibilidade) + Storage Centralizado no NAS

## 🟩 Checklist de Execução (Ordem de Prioridade)

### [ ] Fase 1: Storage & Resiliência (NAS)
- [x] Instalação de novos HDs e configuração de RAID 1 no DNS-320L.
- [ ] Migração da pasta cluster-data do Pi-Master para o NAS.
- [ ] Atualização dos volumes das Stacks no Portainer (NFS/CIFS).

### [ ] Fase 2: Estabilidade e Defesa (OOM Killer)
- [ ] Implementação de limits e reservations em todas as Stacks.
- [ ] Configuração de healthchecks nos serviços críticos (HA, MQTT, MariaDB).

### [ ] Fase 3: Padronização Genérica (Node-N)
- [ ] Renomeação do pi-master para pi-node-1.
- [x] Renomeação do pi-worker para pi-node-2.
- [ ] Implementação de labels nos nós.

```bash
docker node update --label-add workload=light pi-node-1 &&
docker node update --label-add workload=light pi-node-2 &&
docker node update --label-add workload=medium pi-node-3 &&
docker node update --label-add workload=heavy pi-node-4 &&
docker node update --label-add workload=heavy pi-node-5
```

### [ ] Fase 4: Expansão do Cluster
- [ ] Provisionamento dos novos nós Pi 3 (pi-node-3).
- [ ] Promoção dos nós a managers (quórum de 3).

## 🛠️ Instruções Técnicas

### 1. Migração para o NAS (RAID 1)
O objetivo é que nenhum Pi guarde dados essenciais no cartão SD.

**Como fazer:**
1. Formate os HDs novos no D-Link como RAID 1.
2. Crie um compartilhamento SMB/CIFS chamado cluster-data.
3. No Master, use o comando `rsync -avz /home/pi/cluster-data/ /caminho/do/nas/` para mover os dados mantendo permissões.
4. No Portainer, altere os volumes das Stacks de local para o driver cifs, apontando para o IP 192.168.1.100.

### 2. Blindagem de Memória (Limits)
Evita que o Pi 3 trave quando o Navidrome ou Maloja consumirem muita RAM.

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

## 🔐 Fase 5: Padronização de Variáveis de Ambiente

### 🎯 Objetivo

* Centralizar configurações
* Evitar hardcode em stacks
* Facilitar manutenção e migração
* Proteger dados sensíveis (senhas, tokens)

---

## 📁 Estrutura recomendada

Criar um diretório padrão no cluster:

```bash
/home/pi/cluster-config/
```

Organizar por serviço:

```bash
cluster-config/
├── global.env
├── pihole.env
├── cloudflare.env
├── kopia.env
├── media.env
├── iot.env
```

---

## 🌍 Arquivo global (compartilhado)

`global.env`

```env
TZ=America/Sao_Paulo
PUID=1000
PGID=1000
```

👉 Usado por praticamente todos os serviços.

---

## 🌐 DNS (Pi-hole)

`pihole.env`

```env
TZ=America/Sao_Paulo
PIHOLE_PASSWORD=admin

PRIMARY_PIHOLE=http://192.168.1.101:8081
SECONDARY_PIHOLE=http://192.168.1.102:8081
```

---

## ☁️ Cloudflare Tunnel

`cloudflare.env`

```env
TUNNEL_TOKEN=SEU_TOKEN_AQUI
```

⚠️ Nunca deixar token direto no YAML.

---

## 💾 Backup (Kopia)

`kopia.env`

```env
TZ=America/Sao_Paulo
KOPIA_PASSWORD=mestre
KOPIA_USER=admin
KOPIA_SERVER_PASSWORD=senha_forte
```

---

## 🎵 Mídia

`media.env`

```env
TZ=America/Sao_Paulo
ND_LOGLEVEL=info
ND_SESSIONTIMEOUT=24h
```

---

## 🏠 IoT

`iot.env`

```env
TZ=America/Sao_Paulo
PUID=1000
PGID=1000
```

---

## ⚙️ Como usar nas Stacks

Dentro do `docker-compose.yml`:

```yaml
env_file:
  - /home/pi/cluster-config/global.env
  - /home/pi/cluster-config/iot.env
```

---

## ⚠️ Boas práticas IMPORTANTES

### 🔹 1. Não misturar env com YAML

Evite isso:

```yaml
environment:
  - PASSWORD=123
```

Prefira sempre `.env`.

---

### 🔹 2. Controle de permissões

```bash
chmod 600 *.env
```

👉 Protege senhas e tokens.

---

### 🔹 3. Backup dos envs

Inclua no Kopia:

```bash
/home/pi/cluster-config
```

👉 Sem isso, você perde toda configuração do cluster.

---

### 🔹 4. Padronização de nomes

Sempre usar:

* UPPERCASE
* underscore `_`
* nomes claros

Ex:

* `PIHOLE_PASSWORD`
* `KOPIA_SERVER_PASSWORD`

---

### 🔹 5. Separar sensível de não sensível (opcional avançado)

Se quiser evoluir depois:

```bash
global.env
secrets.env
```

---

## 🚀 Evolução futura (opcional)

Quando quiser subir o nível:

* Migrar para Docker Secrets (Swarm)
* Integrar com Vault
* Versionar configs no Git (sem secrets)

---

## 🏁 Resultado esperado

* YAMLs mais limpos
* Menos erro humano
* Migração simples entre nodes
* Segurança melhorada
* Infra mais profissional

---
