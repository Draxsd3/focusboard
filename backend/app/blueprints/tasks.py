from datetime import datetime, timezone

from flask import Blueprint, jsonify, request
from pydantic import ValidationError

from app.schemas import TaskCreate, TaskUpdate

tasks_bp = Blueprint("tasks", __name__, url_prefix="/api")

TASKS = [
    {
        "id": 1,
        "title": "Planejar a semana",
        "owner": "Renan",
        "category": "trabalho",
        "priority": "alta",
        "done": False,
        "created_at": "2026-06-01T09:00:00Z",
    },
    {
        "id": 2,
        "title": "Estudar Flask",
        "owner": "Renan",
        "category": "estudo",
        "priority": "media",
        "done": False,
        "created_at": "2026-06-01T10:30:00Z",
    },
    {
        "id": 3,
        "title": "Revisar anotacoes",
        "owner": "Renan",
        "category": "estudo",
        "priority": "baixa",
        "done": True,
        "created_at": "2026-06-01T11:15:00Z",
    },
]


def next_task_id():
    return max(task["id"] for task in TASKS) + 1 if TASKS else 1


@tasks_bp.get("/tasks")
def list_tasks():
    """
    Lista as tarefas cadastradas.
    ---
    tags:
      - Tasks
    summary: Lista todas as tarefas
    responses:
      200:
        description: Retorna a lista de tarefas do FocusBoard.
        schema:
          type: object
          properties:
            total:
              type: integer
              example: 3
            tasks:
              type: array
              items:
                type: object
                properties:
                  id:
                    type: integer
                    example: 1
                  title:
                    type: string
                    example: Planejar a semana
                  owner:
                    type: string
                    example: Renan
                  category:
                    type: string
                    example: trabalho
                  priority:
                    type: string
                    example: alta
                  done:
                    type: boolean
                    example: false
                  created_at:
                    type: string
                    example: 2026-06-01T09:00:00Z
    """
    return jsonify({"total": len(TASKS), "tasks": TASKS})


@tasks_bp.get("/tasks/summary")
def task_summary():
    """
    Exibe um resumo das tarefas.
    ---
    tags:
      - Tasks
    summary: Retorna indicadores das tarefas
    responses:
      200:
        description: Retorna totais por status e prioridade.
        schema:
          type: object
          properties:
            total:
              type: integer
              example: 3
            completed:
              type: integer
              example: 1
            pending:
              type: integer
              example: 2
            by_priority:
              type: object
              example:
                baixa: 1
                media: 1
                alta: 1
    """
    by_priority = {"baixa": 0, "media": 0, "alta": 0}
    completed = 0

    for task in TASKS:
        by_priority[task["priority"]] += 1
        if task["done"]:
            completed += 1

    return jsonify(
        {
            "total": len(TASKS),
            "completed": completed,
            "pending": len(TASKS) - completed,
            "by_priority": by_priority,
        }
    )


@tasks_bp.post("/tasks")
def create_task():
    """
    Cria uma nova tarefa.
    ---
    tags:
      - Tasks
    summary: Cadastra uma tarefa com validacao Pydantic
    parameters:
      - in: body
        name: task
        required: true
        schema:
          type: object
          required:
            - title
            - owner
          properties:
            title:
              type: string
              example: Criar prototipo em Flet
            owner:
              type: string
              example: Renan
            category:
              type: string
              enum: [estudo, saude, trabalho, pessoal]
              example: estudo
            priority:
              type: string
              enum: [baixa, media, alta]
              example: alta
    responses:
      201:
        description: Tarefa cadastrada com sucesso.
      400:
        description: Erro de validacao.
    """
    payload = request.get_json(silent=True) or {}

    try:
        data = TaskCreate.model_validate(payload)
    except ValidationError as error:
        return jsonify({"message": "Dados invalidos", "errors": error.errors()}), 400

    task = {
        "id": next_task_id(),
        "title": data.title,
        "owner": data.owner,
        "category": data.category,
        "priority": data.priority,
        "done": False,
        "created_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
    }
    TASKS.append(task)

    return jsonify({"message": "Tarefa criada com sucesso", "task": task}), 201


@tasks_bp.put("/tasks/<int:task_id>")
def update_task(task_id):
    """
    Atualiza uma tarefa existente.
    ---
    tags:
      - Tasks
    summary: Edita campos de uma tarefa (PATCH semantico via PUT)
    parameters:
      - in: path
        name: task_id
        type: integer
        required: true
      - in: body
        name: task
        required: true
        schema:
          type: object
          properties:
            title:
              type: string
            owner:
              type: string
            category:
              type: string
            priority:
              type: string
            done:
              type: boolean
    responses:
      200:
        description: Tarefa atualizada.
      400:
        description: Dados invalidos.
      404:
        description: Tarefa nao encontrada.
    """
    task = next((t for t in TASKS if t["id"] == task_id), None)
    if task is None:
        return jsonify({"message": "Tarefa nao encontrada"}), 404

    payload = request.get_json(silent=True) or {}
    try:
        data = TaskUpdate.model_validate(payload)
    except ValidationError as error:
        return jsonify({"message": "Dados invalidos", "errors": error.errors()}), 400

    if data.title is not None:
        task["title"] = data.title
    if data.owner is not None:
        task["owner"] = data.owner
    if data.category is not None:
        task["category"] = data.category
    if data.priority is not None:
        task["priority"] = data.priority
    if data.done is not None:
        task["done"] = data.done

    return jsonify({"message": "Tarefa atualizada com sucesso", "task": task})


@tasks_bp.delete("/tasks/<int:task_id>")
def delete_task(task_id):
    """
    Remove uma tarefa.
    ---
    tags:
      - Tasks
    summary: Exclui uma tarefa pelo ID
    parameters:
      - in: path
        name: task_id
        type: integer
        required: true
    responses:
      200:
        description: Tarefa removida.
      404:
        description: Tarefa nao encontrada.
    """
    task = next((t for t in TASKS if t["id"] == task_id), None)
    if task is None:
        return jsonify({"message": "Tarefa nao encontrada"}), 404

    TASKS.remove(task)
    return jsonify({"message": "Tarefa removida com sucesso"})

