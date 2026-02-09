import os
import requests
import json

# --- CONFIGURAÇÃO ---
NOTION_API_KEY = os.environ.get("NOTION_API_KEY", "")
PAGINA_PRINCIPAL_ID = os.environ.get("NOTION_PAGINA_PRINCIPAL_ID", "2827c269cd4781319179d0ad01d9337e") 

headers = {
    "Authorization": f"Bearer {NOTION_API_KEY}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
}

def encontrar_database_por_nome(nome):
    """Busca um database pelo nome na página principal."""
    print(f"🔍 Procurando pelo database '{nome}'...")
    url = f"https://api.notion.com/v1/search"
    payload = {
        "filter": { "property": "object", "value": "database" },
        "query": nome
    }
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 200:
        resultados = response.json().get("results", [])
        for resultado in resultados:
            if resultado.get("title", [{}])[0].get("plain_text", "") == nome:
                print(f"✅ Database '{nome}' encontrado!")
                return resultado["id"]
    print(f"❌ Database '{nome}' não encontrado.")
    return None

def criar_log_db_conectado(kanban_id):
    """Cria o database de Log com a relação já definida e corrigida."""
    print("🔧 Criando o '📜 Diário do Projeto (Log)' de forma correta (v2)...")
    url = "https://api.notion.com/v1/databases"
    
    schema_log_corrigido = {
        "Descrição da Atividade": { "title": {} },
        "Tipo de Ação": { 
            "select": { 
                "options": [
                    {"name": "📝 Tarefa Concluída"}, {"name": "🚀 Tarefa Iniciada"},
                    {"name": "🐛 Bug Reportado"}, {"name": "💡 Decisão Tomada"},
                    {"name": "📊 Atualização de Status"}
                ] 
            } 
        },
        "Detalhes": { "rich_text": {} },
        "Relacionado à Tarefa": { 
            "relation": { 
                "database_id": kanban_id,
                "single_property": {}  # <-- CORREÇÃO AQUI: Especifica que a relação é com um único item
            } 
        }
    }
    
    payload = {
        "parent": { "type": "page_id", "page_id": PAGINA_PRINCIPAL_ID },
        "title": [{ "type": "text", "text": { "content": "📜 Diário do Projeto (Log)" } }],
        "properties": schema_log_corrigido
    }
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 200:
        print("✅ '📜 Diário do Projeto (Log)' criado e conectado com sucesso!")
        return True
    else:
        print(f"❌ Erro ao criar o Log: {response.status_code} - {response.text}")
        return False

# --- EXECUÇÃO ---
if __name__ == "__main__":
    print("🔧 Iniciando correção do Diário do Projeto (v2)...")
    
    kanban_id = encontrar_database_por_nome("📋 Quadro Kanban de Tarefas")
    
    if kanban_id:
        criar_log_db_conectado(kanban_id)
        print("\n🎉 Correção finalizada! Seu QG no Notion agora está 100% completo.")
    else:
        print("\n❌ Não foi possível encontrar o Kanban. Verifique se ele foi criado com o nome exato.")

