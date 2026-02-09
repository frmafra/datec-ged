import os
import requests
import json

# --- CONFIGURAÇÃO ---
NOTION_API_KEY = os.environ.get("NOTION_API_KEY", "")

headers = {
    "Authorization": f"Bearer {NOTION_API_KEY}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
}

def encontrar_database_por_nome(nome):
    print(f"🔍 Procurando pelo database '{nome}'...")
    url = f"https://api.notion.com/v1/search"
    payload = {"filter": {"property": "object", "value": "database"}, "query": nome}
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 200:
        resultados = response.json().get("results", [])
        for resultado in resultados:
            if resultado.get("title", [{}])[0].get("plain_text", "") == nome:
                print(f"✅ Database '{nome}' encontrado!")
                return resultado["id"]
    print(f"❌ Database '{nome}' não encontrado.")
    return None

def registrar_entrada_no_log(db_log_id, tarefa_relacionada_id):
    print("📝 Registrando a conclusão do QG no Diário do Projeto...")
    url = "https://api.notion.com/v1/pages"
    
    payload = {
        "parent": { "database_id": db_log_id },
        "properties": {
            "Descrição da Atividade": { "title": [{ "text": { "content": "QG do Projeto GED montado no Notion com sucesso!" } }] },
            "Tipo de Ação": { "select": { "name": "📝 Tarefa Concluída" } },
            "Detalhes": { "rich_text": [{ "text": { "content": "Foram criados e configurados os três databases: Kanban de Tarefas, Repositório de Documentos e o Diário do Projeto. O sistema está pronto para gerenciar as próximas etapas do desenvolvimento." } }] },
            "Relacionado à Tarefa": { "relation": [{ "id": tarefa_relacionada_id }] }
        }
    }
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 200:
        print("✅ Entrada registrada com sucesso no Diário! Parabéns!")
    else:
        print(f"❌ Erro ao registrar: {response.status_code} - {response.text}")

# --- EXECUÇÃO ---
if __name__ == "__main__":
    log_id = encontrar_database_por_nome("📜 Diário do Projeto (Log)")
    kanban_id = encontrar_database_por_nome("📋 Quadro Kanban de Tarefas")
    
    if log_id and kanban_id:
        registrar_entrada_no_log(log_id, kanban_id)

