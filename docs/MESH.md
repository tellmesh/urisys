# TellMesh mesh — mapa paczek (centrum: urisys)

Stan: 2026-06-18. **urisys** jest centralnym orchestratorem URI control plane; pozostałe repo to capability packi, runtime edge, kontrakty i router intencji.

## Diagram warstw

```mermaid
flowchart TB
  subgraph contracts [Kontrakty]
    MC[markpact-contracts]
    MP[markpact-pololu / device packs]
  end

  subgraph orchestration [Orchestracja — urisys]
    US[urisys CLI + managers]
    USN[urisys-node slave]
    LAB[urisys-automation-lab]
  end

  subgraph routing [Routing intencji]
    UR[uriresolver / uri_resolver]
    UC[uricore / uri_control]
  end

  subgraph edge [Edge runtime]
    EDGE[uri_control.edge]
    HOST[uritic-host / *-edge CLIs]
    FW[ESP32 firmware]
  end

  subgraph packs [Capability packs]
    P1[uristepper uriscreen urishell]
    P2[urikvm urirdp uribrowser]
    P3[uristt uriwebrtc urimessage]
  end

  MC --> US
  MP --> US
  US --> UC
  US --> UR
  UC --> UR
  UR -->|http mqtt| HOST
  UR -->|mqtt| FW
  EDGE --> HOST
  US --> EDGE
  US --> P1
  US --> P2
  US --> P3
  USN --> UC
```

## Zasada podziału

```text
Markpact     → CO (capability, flow, policy declaration, risk)
urisys       → wykonanie, approval, flow runner, events, CLI, analyze/lint
uriresolver    → GDZIE + JAK (resolve → transport → koperta wire → operation/shell policy)
uricore      → registry, dispatch, handlers, approval/scheme policy, event store
*-edge/host  → runtime fizyczny (HTTP/MQTT /uri/call)
```

Dwa poziomy policy:
- **uricore** (dispatch-gate): approval, allowed/denied schemes — per route.
- **uriresolver** (`uri_resolver.policy`): deklaratywne limity payloadu i shell allowlist
  z `policy:` w resolverze, egzekwowane w `uri_control.edge` **przed** handlerem
  (i dla dry-run), więc bezpieczeństwo nie zależy od implementacji handlera/firmware.

UriRouter **nie routuje pakietów** — routuje **intencje** (`operation` z URI).

## Paczki rdzeniowe (zależności urisys)

| Paczka | Repo | Moduł import | Rola względem urisys |
|--------|------|--------------|----------------------|
| **urisys** | [tellmesh/urisys](https://github.com/tellmesh/urisys) | `urisys` | CLI, PackManager, Markpact, FlowController, BridgeManager |
| **uriresolver** | [tellmesh/uriresolver](https://github.com/tellmesh/uriresolver) | `uri_resolver` | Resolver YAML, HTTP/MQTT delegate, envelope |
| **uricore** | [tellmesh/uricontrol](https://github.com/tellmesh/uricontrol) | `uri_control` + `uri_control.edge` | CapabilityRegistry, policy, handlers, edge Runtime |
| **urioperators** | [tellmesh/urioperators](https://github.com/tellmesh/urioperators) | `urioperators` | Wspólne helpery LLM (chat, plan, decide) |
| **urisys-node** | [tellmesh/urisys-node](https://github.com/tellmesh/urisys-node) | `urisys_node` | Slave node, lazy pack load, screen capture |
| **markpact-contracts** | [tellmesh/markpact-contracts](https://github.com/tellmesh/markpact-contracts) | — | Przykłady resolverów, transport binding, procesy |

## Przepływ wywołania (Pololu / stepper)

```mermaid
sequenceDiagram
  participant C as Client / flow
  participant U as urisys
  participant R as uriresolver
  participant H as uritic-host
  participant D as driver ticcmd/I²C

  C->>U: markpact run / POST /uri/call
  U->>R: resolve_uri + delegate_transport_call
  alt transport http/mqtt
    R->>H: {uri, payload, context}
    H->>D: execute
    D-->>H: result
    H-->>R: response
    R-->>U: delegated result
  else transport local
    U->>U: uri_control handler in-process
  end
```

Przykład end-to-end: [markpact-pololu](https://github.com/tellmesh/markpact-pololu) · [URI-ROUTER.md](https://github.com/tellmesh/markpact-pololu/blob/main/docs/URI-ROUTER.md).

## Capability packs (rejestrowane przez urisys)

| Scheme | Repo | Edge / Docker glue | Port (typ.) |
|--------|------|-------------------|-------------|
| `stepper://` | [uristepper](https://github.com/tellmesh/uristepper) | [uristepperedge](https://github.com/tellmesh/uristepperedge), [markpact-pololu](https://github.com/tellmesh/markpact-pololu) | 8791 |
| `screen://` | [uriscreen](https://github.com/tellmesh/uriscreen) | [urisys-node](https://github.com/tellmesh/urisys-node) | 8790 |
| `shell://` | [urishell](https://github.com/tellmesh/urishell) | urirdpedge, urisys-node | — |
| `rdp://` | [urirdp](https://github.com/tellmesh/urirdp) | [urirdpedge](https://github.com/tellmesh/urirdpedge), [urirdp-docker](https://github.com/tellmesh/urisys/tree/main/urirdp-docker) | 8795 |
| `kvm://` `him://` `ocr://` `llm://` | [urikvm](https://github.com/tellmesh/urikvm) [urihim](https://github.com/tellmesh/urihim) [uriocr](https://github.com/tellmesh/uriocr) [urillm](https://github.com/tellmesh/urillm) | [urikvmedge](https://github.com/tellmesh/urikvmedge), [urikvm-docker](https://github.com/tellmesh/urisys/tree/main/urikvm-docker) | 8794 |
| `browser://` | [uribrowser](https://github.com/tellmesh/uribrowser) | [uribrowser-docker](https://github.com/tellmesh/urisys/tree/main/uribrowser-docker) | 8797 |
| `env://` | [urienv](https://github.com/tellmesh/urienv) | [urienv-docker](https://github.com/tellmesh/urisys/tree/main/urienv-docker) | 8798 |
| `stt://` `webrtc://` `message://` | [uristt](https://github.com/tellmesh/uristt) [uriwebrtc](https://github.com/tellmesh/uriwebrtc) [urimessage](https://github.com/tellmesh/urimessage) | [urisys-automation-lab](https://github.com/tellmesh/urisys-automation-lab) | 8099 |
| `mail://` `office://` | [urimail](https://github.com/tellmesh/urimail) [urioffice](https://github.com/tellmesh/urioffice) | — | — |
| `vql://` | [urivql](https://github.com/tellmesh/urivql) | forward worker | — |
| `lease://` | [urilease](https://github.com/tellmesh/urilease) | `urilease serve` (systemd loopback) | 8799 |

Pełna tabela layoutu: [`PACKAGES.md`](PACKAGES.md).

## Narzędzia workflow (opcjonalne)

| Repo | Rola względem urisys |
|------|----------------------|
| [uri2flow](https://github.com/tellmesh/uri2flow) | Kompilacja grafów flow |
| [uri3](https://github.com/tellmesh/uri3) | Resolver schematów URI3 (≠ UriRouter transport) |
| [uri2ops](https://github.com/tellmesh/uri2ops) | Operacje / pipeline ops |
| [uri2run](https://github.com/tellmesh/uri2run) | Run artifacts |
| [uri2pact](https://github.com/tellmesh/uri2pact) | Markpact tooling |
| [nl2uri](https://github.com/tellmesh/nl2uri) | NL → URI (eksperymentalne) |

## Workspace dev

```text
tellmesh/
├── urisys/              ★ orchestrator (ten dokument)
├── uriresolver/           ★ resolve + transport delegate
├── uricore/             capability dispatch + uri_control.edge
├── urioperators/        LLM helpers
├── urisys-node/         slave
├── markpact-contracts/  shared contracts
├── markpact-pololu/     Pololu reference + resolver generator
└── {uristepper,urikvm,…}/  capability packs
```

```bash
cd tellmesh/urisys
uv sync
pip install -e ../uriresolver -e ../uricore

urisys routes --packs all
urisys markpact validate markpact-contracts/packs/machine-cycle-process.markpact.md
```

## Resolver config (uriresolver)

```yaml
# profiles/urisys.runtime.hybrid.yaml (generated from markpact-pololu/targets.yaml)
environment: edge-linux
targets:
  tic-t249-pc:
    transport: http
    endpoint: http://127.0.0.1:8791/uri/call
  tic-t249-esp32:
    transport: http
    endpoint: http://esp32-tic.local:8791/uri/call
```

Ładowanie w urisys:

```bash
export URISYS_RESOLVER_CONFIG=profiles/urisys.runtime.hybrid.yaml
urisys markpact run … --config profiles/edge.config.yaml
```

API Python:

```python
from uri_resolver import UriRouter

router = UriRouter()
router.load("profiles/urisys.runtime.hybrid.yaml")
router.delegate("stepper://tic-t249/axis/x/query/status", {}, {"dry_run": True})
```

## Policy (uriresolver `uri_resolver.policy`)

Resolver może deklarować centralne reguły egzekwowane przez `uri_control.edge`
przed handlerem — niezależne od implementacji urządzenia:

```yaml
policy:
  operations:                       # limity numeryczne payloadu per operacja
    stepper.move_relative:
      max: { steps: 10000, speed_sps: 1200 }
      min: { steps: -10000 }
    "*": { max: { speed_sps: 2000 } }   # default; reguła per-op nadpisuje pole
  shell:                            # allowlist/deny dla shell.run
    allowlist: [echo, apt-get, systemctl]
    deny:      [rm, curl, nc, ssh]
    timeout_ms: 10000
```

Naruszenie → `Runtime.call` zwraca `{ok:false, type: policy_limit_exceeded | policy_shell_denied}`
i emituje event `*.policy_denied`; handler nie jest wywoływany. Działa też dla
delegacji transportowej (PC/ESP32 i tak walidują u siebie — defence in depth).

Przykład: [urisys.runtime.resolver.yaml](https://github.com/tellmesh/markpact-contracts/blob/main/packs/examples/urisys.runtime.resolver.yaml).

## Dystrybucja (skrót)

| Paczka | Instalacja slave |
|--------|------------------|
| uricore | GitHub Release wheel (includes `uri_control.edge`) |
| urisys-node | GitHub Release wheel |
| uriresolver | GitHub Release v0.1.0 / PyPI (plan) |

Szczegóły: [`DISTRIBUTION.md`](DISTRIBUTION.md) · [`REPOS.md`](REPOS.md) · [`NODE-SETUP.md`](NODE-SETUP.md).

## Powiązana dokumentacja

| Dokument | Temat |
|----------|-------|
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Warstwy urisys monorepo |
| [`PROCESS-ARCHITECTURE.md`](PROCESS-ARCHITECTURE.md) | Markpact vs resolver vs marksync |
| [`PACKAGES.md`](PACKAGES.md) | Layout packów i docker glue |
| [`REPOS.md`](REPOS.md) | Mapowanie GitHub |
| [markpact-pololu/REFACTORING.md](https://github.com/tellmesh/markpact-pololu/blob/main/docs/REFACTORING.md) | Status refaktoryzacji UriRouter |
| [uriresolver/README.md](https://github.com/tellmesh/uriresolver/blob/main/README.md) | API pakietu uriresolver |

## Roadmap

| Etap | Status |
|------|--------|
| Wyodrębnienie `uriresolver` z `uricore` | ✅ 0.1.0 |
| Usunięcie legacy ``uri_control.edge`` | ✅ → `uri_control.edge` w uricore |
| Shimy `uri_control.resolver/transport/envelope` | ✅ |
| `urisys` zależność bezpośrednia | ✅ |
| Centralna `policy.operations` (limity payloadu w runtime) | ✅ `uri_resolver.policy` |
| `policy.shell` allowlist/deny dla `shell.run` | ✅ `uri_resolver.policy` |
| Markpact profil v1alpha (analyze/lint: requires.schemes vs uses.packs) | ✅ `markpact_profile` |
| PyPI publish `uriresolver` | 📋 |
| `uriresolver-embedded` / `uri_routes.h` (marksync) | 📋 |
| `analyze --json` jako stabilny kontrakt CI + risk preflight | 📋 |
