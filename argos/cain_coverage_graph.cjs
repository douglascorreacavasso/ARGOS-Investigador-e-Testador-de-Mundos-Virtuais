"use strict";
const G=require("./cain24/R17/motores/grafo_aprendizado.js");
let s="";process.stdin.setEncoding("utf8");process.stdin.on("data",x=>{s+=x;if(s.length>10000000)process.exit(2)});
process.stdin.on("end",()=>{const g=new G("argos-cain-virtual-fixture",{armazenamento:null,tarefa:"cobertura-testes"});
for(const e of JSON.parse(s)){if(!/^[0-9a-f]{64}$/.test(e.id)||!["pair","single"].includes(e.kind)||typeof e.ok!=="boolean")throw Error("invalid");g.registrar("coverage-gap",e.kind,"verified-test-coverage",e.ok,1,null,e.id);}
console.log(JSON.stringify(g.exportarJson()));});
