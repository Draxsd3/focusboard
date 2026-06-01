# FocusBoard

Aplicacao full stack simples para organizar tarefas de foco diario.

O projeto contem:

- Backend em Flask organizado com Blueprints
- Documentacao Swagger por docstring
- Validacao de POST com Pydantic
- Frontend em Flet consumindo a API
- Landing page estatica em HTML, CSS e Tailwind

## Estrutura

```txt
backend/
  app/
    blueprints/
    schemas.py
  run.py
frontend/
  main.py
landing/
  index.html
  styles.css
requirements.txt
```

## Instalar dependencias

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Executar backend

```bash
python backend/run.py
```

API:

```txt
http://127.0.0.1:5000
```

Swagger:

```txt
http://127.0.0.1:5000/apidocs
```

## Endpoints principais

```http
GET /api/tasks
GET /api/tasks/summary
POST /api/tasks
```

Exemplo de POST:

```json
{
  "title": "Criar tela em Flet",
  "owner": "Renan",
  "category": "estudo",
  "priority": "alta"
}
```

## Executar frontend Flet

Com o backend rodando:

```bash
python frontend/main.py
```

## Executar landing page

```bash
cd landing
python -m http.server 8080
```

Acesse:

```txt
http://127.0.0.1:8080
```

