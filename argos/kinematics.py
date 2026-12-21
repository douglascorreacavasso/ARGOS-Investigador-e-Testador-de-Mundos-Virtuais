"""Measured position/velocity audit under declared constant acceleration."""
import math
import numpy as np
from .spatial import vector,number
from .engine import digest


def audit(scene):
    if not isinstance(scene,dict) or scene.get('schema_version')!=1:raise ValueError('Contrato v1 obrigatório')
    a=np.array(vector(scene['acceleration']));tol_p=number(scene.get('position_tolerance',.01));tol_v=number(scene.get('velocity_tolerance',.01))
    if not 0<=tol_p<=100 or not 0<=tol_v<=100:raise ValueError('Tolerâncias inválidas')
    samples=scene['samples']
    if not 2<=len(samples)<=2000:raise ValueError('2–2000 amostras')
    rows=[(number(s['t']),np.array(vector(s['position'])),np.array(vector(s['velocity']))) for s in samples]
    findings=[];pos_error=vel_error=0.
    for i,((t,p,v),(u,q,w)) in enumerate(zip(rows,rows[1:])):
        dt=u-t
        if not 0<dt<=1e4:raise ValueError('Intervalo temporal inválido')
        ep=float(np.linalg.norm(q-(p+v*dt+.5*a*dt*dt)));ev=float(np.linalg.norm(w-(v+a*dt)))
        pos_error=max(pos_error,ep);vel_error=max(vel_error,ev)
        if ep>tol_p or ev>tol_v:findings.append({'code':'kinematic_residual','segment':i,'position_error':ep,'velocity_error':ev})
    out={'schema_version':1,'input_sha256':digest(scene),'status':'failed' if findings else 'passed','findings':findings,
         'segments':len(rows)-1,'max_position_error':pos_error,'max_velocity_error':vel_error,
         'scope':'Measured samples vs declared constant acceleration; no contact, collision response or physics simulation.'}
    out['sha256']=digest(out);return out


def demo(broken=True):
    return {'schema_version':1,'acceleration':[0,-9.81,0],
            'samples':[{'t':t,'position':[0,5-.5*(7 if broken else 9.81)*t*t,0],
                        'velocity':[0,-(7 if broken else 9.81)*t,0]} for t in (0,.1,.4,1)]}
