"""Local loopback HTTP JSON adapter. User must start and authorize the target."""
import json,urllib.request,urllib.parse
from .world import Observation
class LocalBridge:
    def __init__(self,url,timeout=3):
        p=urllib.parse.urlsplit(url)
        if p.scheme!='http' or p.hostname!='127.0.0.1' or p.username or p.password or not p.port or p.query or p.fragment or p.path not in ('','/'):raise ValueError('Somente http://127.0.0.1:PORTA')
        self.url=url.rstrip('/');self.timeout=timeout
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self,*args,**kwargs):return None
        self.opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    def call(self,path,payload):
        req=urllib.request.Request(self.url+path,json.dumps(payload).encode(),{'Content-Type':'application/json'},method='POST')
        with self.opener.open(req,timeout=self.timeout) as r:
            raw=r.read(65537)
            if len(raw)>65536:raise ValueError('Resposta grande demais')
            o=json.loads(raw)
        if o.get('schema_version')!=1:raise ValueError('Versão de contrato incompatível')
        p=o['position']; score=o['score']; health=o['health']
        if len(p)!=3 or any(type(v) is not int for v in p) or any(type(v) not in (int,float) for v in (score,health)):raise ValueError('Observação inválida')
        return Observation(tuple(p),score,health)
    def reset(self,seed):return self.call('/reset',{'seed':seed,'schema_version':1})
    def step(self,action):return self.call('/step',{'action':list(action),'schema_version':1})
