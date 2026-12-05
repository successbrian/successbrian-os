# Proxmox API Reference for SBOS VM Orchestrator

## Authentication

```bash
# Get ticket (username + password)
curl -k -X POST https://node-echo:8006/api2/json/access/ticket \
  -d 'username=root@pam' \
  -d 'password=<from-vault>'

# Response: {"data":{"ticket":"PVE:root@pam:...","CSRFPreventionToken":"..."}}
# Use ticket as cookie: PVEAuthCookie=<ticket>
# Use CSRF token as header: CSRFPreventionToken: <token>
```

## Common Calls

### List Nodes
```bash
curl -k -b "PVEAuthCookie=$TICKET" \
  -H "CSRFPreventionToken: $TOKEN" \
  https://node-echo:8006/api2/json/nodes
```

### Create VM (qemu)
```bash
curl -k -X POST \
  -b "PVEAuthCookie=$TICKET" \
  -H "CSRFPreventionToken: $TOKEN" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "vmid=100" \
  -d "name=bot-test-1" \
  -d "memory=4096" \
  -d "cores=2" \
  -d "net0=virtio,bridge=vmbr0" \
  -d "scsi0=local-lvm:20" \
  -d "ostype=l26" \
  -d "ide2=local:cloudinit" \
  -d "cipassword=changeme" \
  -d "sshkeys=$(cat /root/.ssh/id_ed25519.pub)" \
  -d "ipconfig0=ip=dhcp" \
  https://node-echo:8006/api2/json/nodes/dl380-1/qemu
```

### Start VM
```bash
curl -k -X POST \
  -b "PVEAuthCookie=$TICKET" \
  -H "CSRFPreventionToken: $TOKEN" \
  https://node-echo:8006/api2/json/nodes/dl380-1/qemu/100/status/start
```

### VM Status
```bash
curl -k -b "PVEAuthCookie=$TICKET" \
  -H "CSRFPreventionToken: $TOKEN" \
  https://node-echo:8006/api2/json/nodes/dl380-1/qemu/100/status/current
```

### Snapshot VM
```bash
curl -k -X POST \
  -b "PVEAuthCookie=$TICKET" \
  -H "CSRFPreventionToken: $TOKEN" \
  -d "snapname=snapshot-$(date +%s)" \
  -d "vmstate=true" \
  https://node-echo:8006/api2/json/nodes/dl380-1/qemu/100/snapshot
```

### List Snapshots
```bash
curl -k -b "PVEAuthCookie=$TICKET" \
  -H "CSRFPreventionToken: $TOKEN" \
  https://node-echo:8006/api2/json/nodes/dl380-1/qemu/100/snapshot
```

### Restore Snapshot
```bash
curl -k -X POST \
  -b "PVEAuthCookie=$TICKET" \
  -H "CSRFPreventionToken: $TOKEN" \
  -d "snapname=snapshot-1234567890" \
  https://node-echo:8006/api2/json/nodes/dl380-1/qemu/100/snapshot/snapshot-1234567890/rollback
```

### Delete VM
```bash
curl -k -X DELETE \
  -b "PVEAuthCookie=$TICKET" \
  -H "CSRFPreventionToken: $TOKEN" \
  https://node-echo:8006/api2/json/nodes/dl380-1/qemu/100
```

### Node Resources (for capacity planning)
```bash
curl -k -b "PVEAuthCookie=$TICKET" \
  -H "CSRFPreventionToken: $TOKEN" \
  https://node-echo:8006/api2/json/nodes/dl380-1/status
```

## GPU Passthrough (for `heavy` profile)

VM config additions:
```
hostpci0: 0000:03:00.0,pcie=1,x-vga=1  # RTX 3060 / Arc B70 PCIe address
machine: q35
bios: ovmf
efidisk0: local-lvm:1,pre-enrolled-keys=1
cpu: host,hidden=1
args: -device vfio-pci,host=03:00.0,bus=pcie.0,addr=0x18,x-vga=1
```

Get PCIe address:
```bash
lspci -nn | grep -i nvidia  # or amd
```

## Python Client Pattern

```python
import requests
import urllib3
urllib3.disable_warnings()

class ProxmoxClient:
    def __init__(self, host, user, password, realm='pam'):
        self.base = f"https://{host}:8006/api2/json"
        self.session = requests.Session()
        self.session.verify = False
        self.auth(user, password, realm)
    
    def auth(self, user, password, realm):
        r = self.session.post(f"{self.base}/access/ticket",
                              data={'username': f'{user}@{realm}', 'password': password})
        r.raise_for_status()
        data = r.json()['data']
        self.ticket = data['ticket']
        self.token = data['CSRFPreventionToken']
        self.session.cookies.set('PVEAuthCookie', self.ticket)
        self.session.headers.update({'CSRFPreventionToken': self.token})
    
    def _req(self, method, path, **kwargs):
        r = self.session.request(method, f"{self.base}{path}", **kwargs)
        r.raise_for_status()
        return r.json()['data']
    
    def create_vm(self, node, vmid, name, memory, cores, disk_gb, cloud_init):
        return self._req('POST', f'/nodes/{node}/qemu',
                         data={'vmid': vmid, 'name': name, 'memory': memory,
                               'cores': cores, 'scsi0': f'local-lvm:{disk_gb}',
                               'ostype': 'l26', 'ide2': 'local:cloudinit',
                               **cloud_init})
    
    def start_vm(self, node, vmid):
        return self._req('POST', f'/nodes/{node}/qemu/{vmid}/status/start')
    
    def snapshot(self, node, vmid, name, vmstate=True):
        return self._req('POST', f'/nodes/{node}/qemu/{vmid}/snapshot',
                         data={'snapname': name, 'vmstate': vmstate})
    
    def rollback(self, node, vmid, snapname):
        return self._req('POST', f'/nodes/{node}/qemu/{vmid}/snapshot/{snapname}/rollback')
    
    def delete_vm(self, node, vmid):
        return self._req('DELETE', f'/nodes/{node}/qemu/{vmid}')
    
    def node_status(self, node):
        return self._req('GET', f'/nodes/{node}/status')
```