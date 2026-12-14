import json
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer

docs=[]
for path in sorted((Path(__file__).parent/'data').glob('*.json')):
    doc=json.loads(path.read_text())
    for r in doc['records']:
        docs.append(dict(source=doc['doc_id'],section=r['section'],text=r['text'],
                         codes=doc.get('equipment',[])))
index=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5))
matrix=index.fit_transform([d['text'] for d in docs])

def retrieve(code, kind, query):
    prefix={'history':'INC-', 'rules':'REGL-', 'card':'CARD-'}[kind]
    scores=(matrix @ index.transform([query]).T).toarray().ravel()
    return [docs[i] for i in scores.argsort()[::-1]
            if docs[i]['source'].startswith(prefix) and docs[i]['section'] != 'Оглавление'
            and (kind=='rules' or code in docs[i]['codes'])
            and scores[i] > (0.16 if kind=='rules' else 0)][:1 if kind=='rules' else 3]
