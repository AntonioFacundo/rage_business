# Cómo correr los tests

## Opción 1: Script simple (sin dependencias)

```bash
cd "c:\Users\WINDOWS 11\Documents\rage framework"
python rage_business_core/run_tests.py
```

Este script ejecuta todos los tests sin necesidad de instalar pytest.

## Opción 2: Con pytest (recomendado para desarrollo)

### Instalar pytest

```bash
pip install pytest
```

### Correr tests

Desde el directorio raíz del proyecto:

```bash
# Agregar el directorio padre al PYTHONPATH
$env:PYTHONPATH="c:\Users\WINDOWS 11\Documents\rage framework"

# Correr todos los tests
python -m pytest rage_business_core/tests/ -v

# Correr un test específico
python -m pytest rage_business_core/tests/test_result.py -v

# Correr con cobertura (requiere pytest-cov)
python -m pytest rage_business_core/tests/ --cov=rage_business_core --cov-report=html
```

## Tests disponibles

- **test_result.py**: Tests para `Result[T, E]` (Ok/Err)
- **test_rng.py**: Tests para RNG determinista
- **test_event_bus.py**: Tests para EventBus

## Agregar nuevos tests

1. Crear archivo `tests/test_<nombre>.py`
2. Importar lo que necesites de `rage_business_core`
3. Escribir funciones `test_*` que usen `assert`
4. Ejecutar con `run_tests.py` o `pytest`
