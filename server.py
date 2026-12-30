import os,json,urllib.request,urllib.error,time
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from collections import defaultdict,deque
key=os.environ.get('OPENAI_API_KEY','')
model=os.environ.get('OPENAI_MODEL','gpt-6.3-astra')
limits=defaultdict(deque)
class Handler(SimpleHTTPRequestHandler):
 def sendjson(self,status,obj):
  raw=json.dumps(obj).encode(); self.send_response(status); self.send_header('Content-Type','application/json'); self.send_header('Cache-Control','no-store'); self.send_header('Content-Length',str(len(raw))); self.end_headers(); self.wfile.write(raw)
 def do_POST(self):
  if self.path!='/api/chat': return self.sendjson(404,{'error':'Not found'})
  if not key:return self.sendjson(503,{'error':'OPENAI_API_KEY is not configured. Add it on the server.'})
  if self.headers.get('Sec-Fetch-Site') not in (None,'same-origin'):return self.sendjson(403,{'error':'Cross-origin request denied'})
  if self.headers.get('Origin') and self.headers['Origin'] not in ('http://'+self.headers.get('Host',''),'https://'+self.headers.get('Host','')):return self.sendjson(403,{'error':'Cross-origin request denied'})
  now=time.time(); ip=self.client_address[0]; bucket=limits[ip]
  while bucket and bucket[0]<now-60:bucket.popleft()
  if len(bucket)>=8:return self.sendjson(429,{'error':'Too many requests. Please wait a minute.'})
  bucket.append(now)
  try:
   length=int(self.headers.get('Content-Length','0'))
   if length>30000:raise ValueError()
   body=json.loads(self.rfile.read(length)); q=body['message']; history=body.get('history',[])
   if not isinstance(q,str) or not q.strip() or len(q)>3000:raise ValueError()
   messages=[{'role':m['role'],'content':m['content'][:3000]} for m in history[-8:] if isinstance(m,dict) and m.get('role') in ('user','assistant') and isinstance(m.get('content'),str)]
   messages.append({'role':'user','content':q})
  except (ValueError,KeyError,TypeError):return self.sendjson(400,{'error':'Invalid message'})
  payload={'model':model,'instructions':'You are Go AI, a helpful StudyNest assistant. Answer in the user’s language. Help with studies and general questions. Use web search for current facts when useful, cite sources, and never claim access to private StudyNest data unless supplied. Do not invent sources.','input':messages,'tools':[{'type':'web_search'}], 'max_output_tokens':1200}
  req=urllib.request.Request('https://api.openai.com/v1/responses',data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
  try:
   with urllib.request.urlopen(req,timeout=65) as response: result=json.load(response)
   texts=[]; sources=[]
   for item in result.get('output',[]):
    if item.get('type')=='message':
     for part in item.get('content',[]):
      if part.get('type')=='output_text':
       texts.append(part.get('text',''))
       for a in part.get('annotations',[]):
        if a.get('type')=='url_citation' and a.get('url','').startswith(('https://','http://')) and a['url'] not in [s['url'] for s in sources]:sources.append({'url':a['url'],'title':a.get('title','Source')})
   self.sendjson(200,{'answer':'\n'.join(texts) or 'No answer returned.','sources':sources[:8]})
  except (urllib.error.URLError,TimeoutError):self.sendjson(502,{'error':'AI service unavailable. Check server API configuration and billing.'})
if __name__=='__main__':
 os.chdir(os.path.dirname(os.path.abspath(__file__)))
 ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','8000'))),Handler).serve_forever()
