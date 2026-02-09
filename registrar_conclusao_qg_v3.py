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
                print(f"✅ Database '{nome}' encontrado! ID: {resultado['id']}")
                return resultado["id"]
    print(f"❌ Database '{nome}' não encontrado.")
    return None

def encontrar_primeira_tarefa_no_kanban(kanban_db_id):
    print("🔍 Procurando por uma tarefa específica no Kanban ('Protótipo Wireframe')...")
    url = f"https://api.notion.com/v1/databases/{kanban_db_id}/query"
    payload = {
        "filter": {
            "property": "Nome da Tarefa",
            "title": { "equals": "Protótipo Wireframe" }
        }
    }
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 200:
        resultados = response.json().get("results", [])
        if resultados:
            tarefa_id = resultados[0]["id"]
            print(f"✅ Tarefa 'Protótipo Wireframe' encontrada! ID: {tarefa_id}")
            return tarefa_id
    print("❌ Tarefa 'Protótipo Wireframe' não encontrada no Kanban.")
    return None

def registrar_entrada_no_log(db_log_id, tarefa_relacionada_id):
    print("📝 Registrando a conclusão do QG no Diário do Projeto...")
    print(f"   -> Usando ID do Log: {db_log_id}")
    print(f"   -> Usando ID da Tarefa: {tarefa_relacionada_id}")
    
    url = "https://api.notion.com/v1/pages"
    
    payload = {
        "parent": { "type": "database_id", "database_id": db_log_id },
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
        print(f"❌ Erro ao registrar: {response.status_code}")
        print(f"   Detalhes do erro: {response.text}")

# --- EXECUÇÃO ---
if __name__ == "__main__":
    print("🔧 Iniciando registro da conclusão (v3 - Versão Final)...")
    log_id = encontrar_database_por_nome("📜 Diário do Projeto (Log)")
    kanban_id = encontrar_database_por_nome("📋 Quadro Kanban de Tarefas")
    
    if log_id and kanban_id:
        tarefa_id = encontrar_primeira_tarefa_no_kanban(kanban_id)
        if tarefa_id:
            registrar_entrada_no_log(log_id, tarefa_id)
        else:
            print("❌ Não foi possível encontrar a tarefa para relacionar.")
    else:
        print("\n❌ Não foi possível encontrar os databases necessários.")

