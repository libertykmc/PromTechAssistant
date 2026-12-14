import json, re
from pathlib import Path
from datetime import datetime
from mcp.server.mcpserver import MCPServer

root = Path(__file__).resolve().parent
server = MCPServer("ПромТех")

@server.tool()
def status(code: str) -> dict:
    """Проверить код и текущий статус в реестре."""
    db = json.loads((root/'registry.json').read_text())
    return db.get(code, {'error': 'Код не найден в реестре'})

@server.tool()
def register(code: str, problem: str, request_id: str) -> dict:
    """Зарегистрировать подтверждённое обращение мастера."""
    if not re.fullmatch('[a-f0-9]{32}', request_id) or not problem.strip():
        return {'error':'Неверные данные'}
    if code not in json.loads((root/'registry.json').read_text()):
        return {'error':'Нет оборудования'}
    folder = root/'tickets'
    folder.mkdir(exist_ok=True)
    file = folder/(request_id+'.json')
    ticket = dict(number='PT-'+request_id[:10].upper(), code=code, problem=problem,
                  created=datetime.now().isoformat(timespec='seconds'), status='Открыта')
    try:
        with file.open('x') as out:
            json.dump(ticket,out,ensure_ascii=False,indent=2)
    except FileExistsError:
        return json.loads(file.read_text())
    return ticket

if __name__ == '__main__':
    server.run(transport='stdio')
