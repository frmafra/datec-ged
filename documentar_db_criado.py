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

def encontrar_tarefa_no_kanban(kanban_db_id, nome_tarefa):
    print(f"🔍 Procurando pela tarefa '{nome_tarefa}' no Kanban...")
    url = f"https://api.notion.com/v1/databases/{kanban_db_id}/query"
    payload = {"filter": {"property": "Nome da Tarefa", "title": { "equals": nome_tarefa }}}
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 200:
        resultados = response.json().get("results", [])
        if resultados:
            tarefa_id = resultados[0]["id"]
            print(f"✅ Tarefa '{nome_tarefa}' encontrada! ID: {tarefa_id}")
            return tarefa_id
    print(f"❌ Tarefa '{nome_tarefa}' não encontrada.")
    return None

def encontrar_opcao_de_status(kanban_db_id, nome_status):
    print(f"🔍 Procurando pela opção de status '{nome_status}'...")
    # Para encontrar opções de select, precisamos pegar a estrutura do database
    url = f"https://api.notion.com/v1/databases/{kanban_db_id}"
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        propriedades = response.json()["properties"]
        opcoes_status = propriedades["Status"]["select"]["options"]
        for opcao in opcoes_status:
            if opcao["name"] == nome_status:
                print(f"✅ Status '{nome_status}' encontrado! ID: {opcao['id']}")
                return opcao["id"]
    print(f"❌ Status '{nome_status}' não encontrado.")
    return None

def atualizar_status_tarefa(tarefa_id, novo_status_id):
    print(f"🔄 Atualizando status da tarefa para 'Em Progresso'...")
    url = f"https://api.notion.com/v1/pages/{tarefa_id}"
    payload = {"properties": {"Status": {"select": {"id": novo_status_id}}}}
    response = requests.patch(url, headers=headers, json=payload)
    if response.status_code == 200:
        print("✅ Status da tarefa atualizado no Kanban!")
        return True
    else:
        print(f"❌ Erro ao atualizar status: {response.text}")
        return False

def registrar_no_diario(db_log_id, tarefa_relacionada_id):
    print("📝 Registrando a criação do Banco de Dados no Diário do Projeto...")
    url = "https://api.notion.com/v1/pages"
    
    payload = {
        "parent": { "type": "database_id", "database_id": db_log_id },
        "properties": {
            "Descrição da Atividade": { "title": [{ "text": { "content": "Banco de Dados PostgreSQL criado com sucesso!" } }] },
            "Tipo de Ação": { "select": { "name": "🚀 Tarefa Iniciada" } },
            "Detalhes": { 
                "rich_text": [{ 
                    "text": { 
                        "content": "Ambiente de Banco de Dados configurado.\n\nComandos executados:\n- CREATE DATABASE ged_datec_db;\n- CREATE USER ged_user WITH PASSWORD 'Luma110703';\n- GRANT ALL PRIVILEGES ON DATABASE ged_datec_db TO ged_user;\n\nPróximo passo: Executar o schema SQL para criar as tabelas." 
                    } 
                }] 
            },
            "Relacionado à Tarefa": { "relation": [{ "id": tarefa_relacionada_id }] }
        }
    }
    
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 200:
        print("✅ Entrada registrada no Diário com sucesso!")
    else:
        print(f"❌ Erro ao registrar no Diário: {response.text}")

# --- EXECUÇÃO ---
if __name__ == "__main__":
    print("🔧 Iniciando documentação da criação do Banco de Dados...")
    
    log_id = encontrar_database_por_nome("📜 Diário do Projeto (Log)")
    kanban_id = encontrar_database_por_nome("📋 Quadro Kanban de Tarefas")
    
    if log_id and kanban_id:
        tarefa_id = encontrar_tarefa_no_kanban(kanban_id, "Banco de Dados Real (PostgreSQL)")
        status_id = encontrar_opcao_de_status(kanban_id, "Em Progresso")
        
        if tarefa_id and status_id:
            # 1. Atualiza o Kanban
            if atualizar_status_tarefa(tarefa_id, status_id):
                # 2. Registra no Diário
                registrar_no_diario(log_id, tarefa_id)
                print("\n🎉 Documentação concluída! Verifique seu Kanban e Diário no Notion.")
            else:
                print("\n❌ Falha ao atualizar o Kanban, não foi possível registrar no Diário.")
        else:
            print("\n❌ Não foi possível encontrar a tarefa ou o status para atualizar.")
    else:
        print("\n❌ Não foi possível encontrar os databases necessários.")

