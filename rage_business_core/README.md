# Rage Business Core

Framework para lógica de negocio con arquitectura limpia. Solo infraestructura genérica, sin código de aplicación.

## Principios

- **CERO dependencias externas**: solo stdlib (typing, dataclasses, datetime, etc.)
- **CERO código de aplicación**: solo tipos, ports (interfaces), EventBus, RNG
- **Determinista y reproducible**: RngPort y ClockPort para replay/tests
- **Estricto**: domain/application solo usan ports, nunca implementaciones concretas

## Estructura

```
rage_business_core/
├── core_types/          # Result, Option, EventBase, ids, timestamp
├── interfaces/          # Ports (LoggerPort, ClockPort, RngPort, etc.)
├── rng/                 # DeterministicRng (implementación de RngPort)
├── event_bus.py         # Bus de eventos in-memory
├── errors.py            # CoreError
└── version.py           # CORE_VERSION
```

## Tipos

- **Result[T, E]**: Ok(value) | Err(error)
- **Option[T]**: Some(value) | Nothing
- **EventBase**: Base para eventos de dominio
- **ids**: Validación de IDs
- **timestamp**: Utilidades de tiempo

## Ports (Interfaces)

Todos los ports son `Protocol` - solo contratos, sin implementaciones:

- **LoggerPort**: debug, info, warn, error
- **ClockPort**: now_utc() (determinista para replay)
- **RngPort**: randint, random, choice, shuffle, sample (determinista)
- **ProfilingPort**: start_span, end_span, record_metric
- **FileStorePort**: exists, read_text, write_text
- **CachePort**: get, set, delete, clear
- **RepositoryPort[T]**: get, save, delete, find_by
- **UnitOfWorkPort**: begin, commit, rollback
- **EventPublisherPort**: publish(event)
- **IdGeneratorPort**: generate()

## EventBus

Bus de eventos in-memory para eventos de dominio:

```python
from rage_business_core import EventBus, EventBase

bus = EventBus()

# Suscribir handler
token = bus.subscribe(UsuarioCreado, lambda ev: print(f"Usuario {ev.usuario_id} creado"))

# Emitir evento
event = UsuarioCreado(usuario_id="123")
bus.emit(event)
```

## RNG Determinista

Para reproducibilidad en tests y replay:

```python
from rage_business_core.rng import DeterministicRng

rng = DeterministicRng()
rng.seed(12345)

# Mismo seed → misma secuencia
value1 = rng.randint(1, 100)
rng.seed(12345)
value2 = rng.randint(1, 100)
assert value1 == value2
```

## Uso

Este core es la base. Las aplicaciones:

1. **Domain**: Define entidades, value objects, eventos (extienden EventBase)
2. **Application**: Define use cases que usan ports (interfaces)
3. **Platform**: Implementa los ports (SQLAlchemy, Redis, FastAPI, etc.)
4. **Kernel**: Ensambla todo (inyecta implementaciones en use cases)

## Reglas

- **Domain/Application**: Solo importan de `rage_business_core` (tipos, ports, EventBus)
- **Platform**: Implementa los ports usando librerías externas (SQLAlchemy, Redis, etc.)
- **Kernel**: Único lugar donde se "cablea" qué implementación usar

## Tests

Para correr los tests:

```bash
# Opción 1: Script simple (sin dependencias)
python rage_business_core/run_tests.py

# Opción 2: Con pytest
pip install pytest
python -m pytest rage_business_core/tests/ -v
```

Ver `TESTS.md` para más detalles.

## Version

`CORE_VERSION = "0.1.0"`
