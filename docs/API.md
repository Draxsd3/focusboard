# API - FocusBoard

## GET /api/tasks

Lista todas as tarefas cadastradas.

## GET /api/tasks/summary

Retorna indicadores como total, pendentes, concluidas e quantidade por prioridade.

## POST /api/tasks

Cria uma nova tarefa usando validacao Pydantic.

Campos aceitos:

- `title`: texto entre 3 e 80 caracteres
- `owner`: texto entre 2 e 60 caracteres
- `category`: `estudo`, `saude`, `trabalho` ou `pessoal`
- `priority`: `baixa`, `media` ou `alta`

