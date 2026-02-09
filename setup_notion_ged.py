import os
import requests
import json
import time

# --- CONFIGURAÇÃO ---
NOTION_API_KEY = os.environ.get("NOTION_API_KEY", "")
PAGINA_PRINCIPAL_ID = os.environ.get("NOTION_PAGINA_PRINCIPAL_ID", "2827c269cd4781319179d0ad01d9337e") 

headers = {
    "Authorization": f"Bearer {NOTION_API_KEY}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
}

def criar_database(pagina_pai_id, titulo, schema):
    """Função genérica para criar um banco de dados no Notion."""
    print(f"🔧 Criando o database: {titulo}...")
    url = "https://api.notion.com/v1/databases"
    payload = {
        "parent": { "type": "page_id", "page_id": pagina_pai_id },
        "title": [{ "type": "text", "text": { "content": titulo } }],
        "properties": schema
    }
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 200:
        print(f"✅ Database '{titulo}' criado com sucesso!")
        return response.json()["id"]
    else:
        print(f"❌ Erro ao criar '{titulo}': {response.status_code} - {response.text}")
        return None

# --- DEFINIÇÃO DAS ESTRUTURAS (SCHEMAS) ---

# Schema para o Kanban de Tarefas
schema_kanban = {
    "Nome da Tarefa": { "title": {} },
    "Status": { 
        "select": { 
            "options": [
                {"name": "A Fazer", "color": "gray"}, {"name": "Em Progresso", "color": "yellow"},
                {"name": "Pronto", "color": "green"}, {"name": "Bloqueado", "color": "red"}
            ] 
        } 
    },
    "Prioridade": { 
        "select": { 
            "options": [
                {"name": "Crítica", "color": "red"}, {"name": "Alta", "color": "orange"},
                {"name": "Média", "color": "yellow"}, {"name": "Baixa", "color": "blue"}
            ] 
        } 
    },
    "Módulo": { "select": { "options": [{"name": "Frontend"}, {"name": "Backend"}, {"name": "Banco de Dados"}, {"name": "Infraestrutura"}, {"name": "Testes"}] } },
    "Responsável": { "people": {} },
    "Prazo": { "date": {} },
    "Descrição": { "rich_text": {} }
}

# Schema para o Diário do Projeto
schema_log = {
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
    "Relacionado à Tarefa": { "relation": { "database_id": None, "synced_property_name": "Relacionado ao Log" } }
}

# Schema para o Repositório de Documentos
schema_docs = {
    "Nome do Documento": { "title": {} },
    "Tipo": { "select": { "options": [{"name": "Relatório"}, {"name": "Código-Fonte"}, {"name": "Documentação API"}, {"name": "Manual"}] } },
    "Status": { "select": { "options": [{"name": "Rascunho"}, {"name": "Revisão"}, {"name": "Final"}] } },
    "Link": { "url": {} }
}

# --- EXECUÇÃO ---
if __name__ == "__main__":
    print("🚀 Iniciando a montagem do QG do Projeto GED no Notion...")

    db_kanban_id = criar_database(PAGINA_PRINCIPAL_ID, "📋 Quadro Kanban de Tarefas", schema_kanban)
    time.sleep(1)
    
    db_log_id = criar_database(PAGINA_PRINCIPAL_ID, "📜 Diário do Projeto (Log)", schema_log)
    time.sleep(1)

    db_docs_id = criar_database(PAGINA_PRINCIPAL_ID, "📁 Repositório de Documentos", schema_docs)
    time.sleep(1)

    if db_log_id and db_kanban_id:
        print("🔗 Conectando o Diário do Projeto ao Kanban...")
        schema_log["Relacionado à Tarefa"]["relation"]["database_id"] = db_kanban_id
        url_update = f"https://api.notion.com/v1/databases/{db_log_id}"
        payload = { "properties": schema_log }
        response = requests.patch(url_update, headers=headers, json=payload)
        if response.status_code == 200:
            print("✅ Conexão entre Log e Kanban criada!")
        else:
            print("❌ Falha ao criar a conexão.")

    if db_kanban_id:
        print("📥 Populando o Kanban com as tarefas atuais...")
        url = f"https://api.notion.com/v1/pages"
        
        tarefas_iniciais = [
            {"nome": "Protótipo Wireframe", "status": "Pronto", "modulo": "Frontend", "prioridade": "Média"},
            {"nome": "Login Diferenciado", "status": "Pronto", "modulo": "Frontend", "prioridade": "Alta"},
            {"nome": "Dashboard Colaborador", "status": "Pronto", "modulo": "Frontend", "prioridade": "Alta"},
            {"nome": "Upload em Massa", "status": "Em Progresso", "modulo": "Frontend", "prioridade": "Média"},
            {"nome": "Banco de Dados Real (PostgreSQL)", "status": "A Fazer", "modulo": "Banco de Dados", "prioridade": "Crítica"},
            {"nome": "APIs REST (Node.js)", "status": "A Fazer", "modulo": "Backend", "prioridade": "Crítica"},
            {"nome": "Sistema de Notificações", "status": "A Fazer", "modulo": "Backend", "prioridade": "Alta"},
            {"nome": "Testes com Usuários", "status": "A Fazer", "modulo": "Testes", "prioridade": "Média"},
        ]

        for tarefa in tarefas_iniciais:
            payload = {
                "parent": { "database_id": db_kanban_id },
                "properties": {
                    "Nome da Tarefa": { "title": [{ "text": { "content": tarefa["nome"] } }] },
                    "Status": { "select": { "name": tarefa["status"] } },
                    "Módulo": { "select": { "name": tarefa["modulo"] } },
                    "Prioridade": { "select": { "name": tarefa["prioridade"] } }
                }
            }
            requests.post(url, headers=headers, json=payload)
            time.sleep(0.5)

        print("✅ Kanban populado com sucesso!")

    print("\n🎉 QG do Projeto GED DATEC montado! Abra sua página no Notion para ver.")
