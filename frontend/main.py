import os
import flet as ft
import requests

API_URL = os.getenv("FOCUSBOARD_API_URL", "http://127.0.0.1:5000/api")

CATEGORY_OPTIONS = ["estudo", "saude", "trabalho", "pessoal"]
PRIORITY_OPTIONS  = ["baixa", "media", "alta"]

PRIORITY_COLOR = {"baixa": "#16a34a", "media": "#d97706", "alta": "#dc2626"}
CATEGORY_COLOR = {"estudo": "#2563eb", "saude": "#16a34a", "trabalho": "#7c3aed", "pessoal": "#db2777"}


def main(page: ft.Page):
    page.title   = "FocusBoard"
    page.bgcolor = "#f3f4f6"
    page.padding = 24

    # ── estado do diálogo de edição ───────────────────────────────────────────
    editing_id   = {"v": None}
    edit_title   = ft.TextField(label="Título",      expand=True)
    edit_owner   = ft.TextField(label="Responsável", width=180)
    edit_cat     = ft.Dropdown(label="Categoria", width=160,
                               options=[ft.dropdown.Option(c, c.capitalize()) for c in CATEGORY_OPTIONS])
    edit_pri     = ft.Dropdown(label="Prioridade", width=140,
                               options=[ft.dropdown.Option(p, p.capitalize()) for p in PRIORITY_OPTIONS])
    edit_msg     = ft.Text("", color="#dc2626", size=12)

    # ── controles principais ──────────────────────────────────────────────────
    new_title    = ft.TextField(label="Título da tarefa", expand=True)
    new_owner    = ft.TextField(label="Responsável", value="Renan", width=180)
    new_cat      = ft.Dropdown(label="Categoria", value="estudo", width=160,
                               options=[ft.dropdown.Option(c, c.capitalize()) for c in CATEGORY_OPTIONS])
    new_pri      = ft.Dropdown(label="Prioridade", value="media", width=140,
                               options=[ft.dropdown.Option(p, p.capitalize()) for p in PRIORITY_OPTIONS])
    status_msg   = ft.Text("", size=13)
    summary_txt  = ft.Text("", size=13, color="#6b7280")
    tasks_col    = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO, expand=True)

    # ── diálogo de edição ─────────────────────────────────────────────────────
    def fechar_dialogo(_=None):
        dlg.open = False
        page.update()

    def salvar_edicao(_):
        payload = {
            "title":    edit_title.value,
            "owner":    edit_owner.value,
            "category": edit_cat.value,
            "priority": edit_pri.value,
        }
        try:
            r = requests.put(f"{API_URL}/tasks/{editing_id['v']}", json=payload, timeout=5)
            d = r.json()
            if r.status_code == 200:
                fechar_dialogo()
                carregar_tarefas()
                set_status("Tarefa atualizada.", ok=True)
            else:
                erros = d.get("errors", [])
                edit_msg.value = erros[0]["msg"] if erros else d.get("message", "Erro.")
                page.update()
        except requests.RequestException:
            edit_msg.value = "Sem conexão com o backend."
            page.update()

    dlg = ft.AlertDialog(
        modal=True,
        title=ft.Text("Editar tarefa", weight=ft.FontWeight.BOLD),
        content=ft.Column([
            ft.Row([edit_title, edit_owner], wrap=True),
            ft.Row([edit_cat, edit_pri]),
            edit_msg,
        ], spacing=12, tight=True, width=500),
        actions=[
            ft.TextButton("Cancelar", on_click=fechar_dialogo),
            ft.ElevatedButton("Salvar",   on_click=salvar_edicao),
        ],
        actions_alignment=ft.MainAxisAlignment.END,
    )
    page.overlay.append(dlg)

    # ── helpers ───────────────────────────────────────────────────────────────
    def set_status(msg, ok=True):
        status_msg.value = msg
        status_msg.color = "#166534" if ok else "#dc2626"
        page.update()

    def abrir_edicao(task):
        editing_id["v"]  = task["id"]
        edit_title.value = task["title"]
        edit_owner.value = task["owner"]
        edit_cat.value   = task["category"]
        edit_pri.value   = task["priority"]
        edit_msg.value   = ""
        dlg.open         = True
        page.update()

    def toggle_done(task_id, current_done):
        try:
            r = requests.put(f"{API_URL}/tasks/{task_id}", json={"done": not current_done}, timeout=5)
            if r.status_code == 200:
                carregar_tarefas()
        except requests.RequestException:
            set_status("Sem conexão com o backend.", ok=False)

    def excluir(task_id):
        try:
            r = requests.delete(f"{API_URL}/tasks/{task_id}", timeout=5)
            if r.status_code == 200:
                carregar_tarefas()
                set_status("Tarefa excluída.", ok=True)
            else:
                set_status(r.json().get("message", "Erro ao excluir."), ok=False)
        except requests.RequestException:
            set_status("Sem conexão com o backend.", ok=False)

    def badge(label, color):
        return ft.Container(
            content=ft.Text(label, size=11, color="white", weight=ft.FontWeight.BOLD),
            bgcolor=color,
            padding=ft.Padding(left=8, right=8, top=3, bottom=3),
            border_radius=20,
        )

    def card(task):
        done  = task["done"]
        tid   = task["id"]
        cor_titulo = "#9ca3af" if done else "#111827"

        return ft.Container(
            bgcolor="#f9fafb" if done else "#ffffff",
            border=ft.Border.all(1, "#e5e7eb"),
            border_radius=10,
            padding=14,
            content=ft.Column([
                ft.Row([
                    ft.Checkbox(
                        value=done,
                        on_change=lambda e, i=tid, d=done: toggle_done(i, d),
                    ),
                    ft.Text(
                        task["title"],
                        size=15,
                        weight=ft.FontWeight.W_600,
                        color=cor_titulo,
                        expand=True,
                    ),
                    badge(task["category"], CATEGORY_COLOR.get(task["category"], "#666")),
                    badge(task["priority"],  PRIORITY_COLOR.get(task["priority"],  "#666")),
                ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Row([
                    ft.Text(f'Responsável: {task["owner"]}', size=12, color="#6b7280"),
                    ft.Row([
                        ft.TextButton(
                            "Editar",
                            icon=ft.Icons.EDIT_OUTLINED,
                            on_click=lambda e, t=task: abrir_edicao(t),
                            style=ft.ButtonStyle(color="#2563eb"),
                        ),
                        ft.TextButton(
                            "Excluir",
                            icon=ft.Icons.DELETE_OUTLINE,
                            on_click=lambda e, i=tid: excluir(i),
                            style=ft.ButtonStyle(color="#dc2626"),
                        ),
                    ], spacing=0),
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ], spacing=6),
        )

    # ── carregar tarefas ──────────────────────────────────────────────────────
    def carregar_tarefas(_=None):
        tasks_col.controls.clear()
        summary_txt.value = "Carregando..."
        page.update()
        try:
            rt = requests.get(f"{API_URL}/tasks",   timeout=5)
            rs = requests.get(f"{API_URL}/tasks/summary", timeout=5)
            rt.raise_for_status()
            rs.raise_for_status()
            dados    = rt.json()
            resumo   = rs.json()
            summary_txt.value = (
                f'Total: {resumo["total"]}  |  '
                f'Pendentes: {resumo["pending"]}  |  '
                f'Concluídas: {resumo["completed"]}'
            )
            if dados["tasks"]:
                for t in dados["tasks"]:
                    tasks_col.controls.append(card(t))
            else:
                tasks_col.controls.append(ft.Text("Nenhuma tarefa cadastrada.", color="#6b7280"))
            set_status("Lista atualizada.", ok=True)
        except requests.RequestException:
            summary_txt.value = ""
            tasks_col.controls.append(
                ft.Text("Não foi possível conectar ao backend.", color="#dc2626")
            )
            set_status("Backend indisponível.", ok=False)

    # ── criar tarefa ──────────────────────────────────────────────────────────
    def criar_tarefa(_):
        payload = {
            "title":    new_title.value,
            "owner":    new_owner.value,
            "category": new_cat.value,
            "priority": new_pri.value,
        }
        try:
            r = requests.post(f"{API_URL}/tasks", json=payload, timeout=5)
            d = r.json()
            if r.status_code == 201:
                new_title.value = ""
                set_status(d["message"], ok=True)
                carregar_tarefas()
            else:
                erros = d.get("errors", [])
                set_status(erros[0]["msg"] if erros else d.get("message", "Erro."), ok=False)
        except requests.RequestException:
            set_status("Não foi possível enviar os dados.", ok=False)

    # ── layout ────────────────────────────────────────────────────────────────
    page.add(
        ft.Column([
            ft.Text("FocusBoard", size=30, weight=ft.FontWeight.BOLD),
            ft.Text("Gerencie suas tarefas de foco.", size=14, color="#6b7280"),
            ft.Divider(height=1, color="#e5e7eb"),

            # formulário nova tarefa
            ft.Container(
                bgcolor="#ffffff",
                border=ft.Border.all(1, "#e5e7eb"),
                border_radius=10,
                padding=18,
                content=ft.Column([
                    ft.Text("Nova tarefa", size=16, weight=ft.FontWeight.W_600),
                    ft.Row([new_title, new_owner, new_cat, new_pri], wrap=True),
                    ft.Row([
                        ft.ElevatedButton(
                            "Salvar",
                            icon=ft.Icons.ADD,
                            on_click=criar_tarefa,
                            bgcolor="#111827",
                            color="white",
                        ),
                        ft.OutlinedButton(
                            "Atualizar",
                            icon=ft.Icons.REFRESH,
                            on_click=carregar_tarefas,
                        ),
                    ]),
                    status_msg,
                ], spacing=12),
            ),

            # cabeçalho da lista
            ft.Row([
                ft.Text("Tarefas", size=18, weight=ft.FontWeight.W_600),
                summary_txt,
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),

            tasks_col,
        ], spacing=16, expand=True)
    )

    carregar_tarefas()


if __name__ == "__main__":
    ft.run(main, view=ft.AppView.WEB_BROWSER, port=8001)
