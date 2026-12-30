#!/usr/bin/env python3
"""AST-aware second-pass screen of the deterministic unflagged sample.

This is a candidate-discovery aid, not an adjudicator. It resolves only
transparent module-level aliases and reports the resolution evidence.
"""
from __future__ import annotations
import ast, hashlib, json, subprocess, tempfile
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT))
from analyzer import analyse_source

REPOS = {
 "psf/requests": "0829e2000fcdc6d2a9874b0d6810d597ae8aeae0",
 "pallets/flask": "49943b5a94413a530761350f04e896f76e8d620e",
 "pallets/click": "fb0a8e1a6283e5267478120a6cc0a01909fff3b0",
}
SUBPROCESS_FUNCS = {"run", "Popen", "call", "check_call", "check_output"}

def dotted(node):
    if isinstance(node, ast.Name): return node.id
    if isinstance(node, ast.Attribute):
        base=dotted(node.value)
        return f"{base}.{node.attr}" if base else None
    return None

def mutable_expr(node, constants):
    if isinstance(node,(ast.List,ast.Dict,ast.Set)): return "literal"
    if isinstance(node,ast.Call) and dotted(node.func) in {"list","dict","set"}: return "constructor"
    if isinstance(node,ast.Name) and node.id in constants:
        return constants[node.id]
    return None

def scan_source(source, path):
    tree=ast.parse(source, filename=path)
    module_aliases={"subprocess":"subprocess","builtins":"builtins"}
    function_aliases={}
    constants={}
    # Resolve import aliases and simple top-level aliases only. No interprocedural inference.
    for node in tree.body:
        if isinstance(node,ast.Import):
            for item in node.names:
                if item.name in {"subprocess","builtins"}:
                    module_aliases[item.asname or item.name]=item.name
        elif isinstance(node,ast.ImportFrom):
            if node.module=="subprocess":
                for item in node.names:
                    if item.name in SUBPROCESS_FUNCS:
                        function_aliases[item.asname or item.name]=("subprocess",item.name)
            elif node.module=="builtins":
                for item in node.names:
                    if item.name in {"eval","exec"}:
                        function_aliases[item.asname or item.name]=("builtins",item.name)
        elif isinstance(node,(ast.Assign,ast.AnnAssign)):
            targets=node.targets if isinstance(node,ast.Assign) else [node.target]
            value=node.value
            if value is None: continue
            resolved=dotted(value)
            for target in targets:
                if not isinstance(target,ast.Name): continue
                name=target.id
                if isinstance(value,ast.Name) and value.id in constants:
                    constants[name]=constants[value.id]
                elif mutable_expr(value,{}) :
                    constants[name]=mutable_expr(value,{})
                elif resolved in {"eval","exec","builtins.eval","builtins.exec"}:
                    function_aliases[name]=("builtins",resolved.split(".")[-1])
                elif resolved in {"subprocess"} or resolved in module_aliases:
                    module_aliases[name]="subprocess" if resolved=="subprocess" else module_aliases[resolved]
                elif isinstance(value,ast.Attribute):
                    base=dotted(value.value)
                    if base in module_aliases and value.attr in SUBPROCESS_FUNCS:
                        function_aliases[name]=("subprocess",value.attr)
                    elif base in module_aliases and value.attr in {"eval","exec"}:
                        function_aliases[name]=("builtins",value.attr)

    rows=[]
    for node in ast.walk(tree):
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
            positional=list(node.args.posonlyargs)+list(node.args.args)
            for arg,default in zip(positional[-len(node.args.defaults):] if node.args.defaults else [],node.args.defaults):
                kind=mutable_expr(default,constants)
                if kind:
                    rows.append({"rule":"SRL001","line":default.lineno,"construct":"mutable-default","parameter":arg.arg,"resolution":kind})
            for arg,default in zip(node.args.kwonlyargs,node.args.kw_defaults):
                kind=mutable_expr(default,constants) if default is not None else None
                if kind:
                    rows.append({"rule":"SRL001","line":default.lineno,"construct":"mutable-keyword-default","parameter":arg.arg,"resolution":kind})
        elif isinstance(node,ast.ExceptHandler) and node.type is None:
            rows.append({"rule":"SRL002","line":node.lineno,"construct":"bare-except","resolution":"AST handler"})
        elif isinstance(node,ast.Call):
            callee=dotted(node.func)
            dynamic=None
            if isinstance(node.func,ast.Name):
                if node.func.id in {"eval","exec"}: dynamic=node.func.id
                elif node.func.id in function_aliases and function_aliases[node.func.id][0]=="builtins":
                    dynamic=function_aliases[node.func.id][1]
            elif callee:
                parts=callee.split(".")
                if len(parts)==2 and parts[0] in module_aliases and module_aliases[parts[0]]=="builtins" and parts[1] in {"eval","exec"}:
                    dynamic=parts[1]
            if dynamic:
                rows.append({"rule":"SRL003","line":node.lineno,"construct":f"{dynamic}-call","callee":callee,"resolution":"direct or transparent alias"})
            subprocess_method=None
            if isinstance(node.func,ast.Name) and node.func.id in function_aliases and function_aliases[node.func.id][0]=="subprocess":
                subprocess_method=function_aliases[node.func.id][1]
            elif callee:
                parts=callee.split(".")
                if len(parts)==2 and parts[0] in module_aliases and module_aliases[parts[0]]=="subprocess" and parts[1] in SUBPROCESS_FUNCS:
                    subprocess_method=parts[1]
            if subprocess_method and any(k.arg=="shell" and isinstance(k.value,ast.Constant) and k.value.value is True for k in node.keywords):
                rows.append({"rule":"SRL004","line":node.lineno,"construct":f"subprocess.{subprocess_method}-shell-true","callee":callee,"resolution":"module/function alias; literal shell=True"})
    return sorted(rows,key=lambda x:(x["line"],x["rule"]))

def main():
    manifest=json.loads((HERE/"UNFLAGGED_SAMPLE.json").read_text())
    output={"scope":"AST-aware candidate screen of the 30 deterministic unflagged files; not independent human adjudication","alias_scope":"imports and simple module-level aliases only; no interprocedural or dynamic data-flow resolution","repositories":[]}
    with tempfile.TemporaryDirectory(prefix="srl-ast-review-") as tmp:
        for index,(name,commit) in enumerate(REPOS.items()):
            root=Path(tmp)/str(index)
            subprocess.run(["git","init",str(root)],check=True,capture_output=True)
            subprocess.run(["git","-C",str(root),"remote","add","origin",f"https://github.com/{name}.git"],check=True,capture_output=True)
            subprocess.run(["git","-C",str(root),"fetch","--depth","1","origin",commit],check=True,capture_output=True)
            subprocess.run(["git","-C",str(root),"checkout","--detach","FETCH_HEAD"],check=True,capture_output=True)
            repo_row={"repository":name,"commit":commit,"files_reviewed":0,"parse_errors":[],"candidate_instances":[],"prototype_missed_candidates":[]}
            for item in manifest[name]["files"]:
                path=item["path"]; file=root/path
                raw=file.read_bytes()
                digest=hashlib.sha256(raw).hexdigest()
                if digest!=item["sha256"]:
                    raise RuntimeError(f"Source hash mismatch: {name}:{path}")
                source=raw.decode("utf-8")
                candidates=scan_source(source,path)
                baseline=analyse_source(source,path)
                baseline_keys={(x.rule_id,x.line) for x in baseline}
                for c in candidates:
                    row={"path":path,"source_sha256":digest,**c,"prototype_emitted_same_rule_line":(c["rule"],c["line"]) in baseline_keys}
                    repo_row["candidate_instances"].append(row)
                    if not row["prototype_emitted_same_rule_line"]:
                        repo_row["prototype_missed_candidates"].append(row)
                repo_row["files_reviewed"]+=1
            output["repositories"].append(repo_row)
    (HERE/"AST_REVIEW.json").write_text(json.dumps(output,indent=2)+"\n")
    lines=["# AST-aware second-pass sample screen","","This report parses each of the 30 pinned, hash-verified files and inspects the four operational rule families. AST parsing handles multiline formatting. The alias resolver is intentionally conservative and limited to imports and simple module-level aliases. Findings are **review candidates**, not ground-truth labels or independently adjudicated false negatives.","","| Repository | Files parsed | AST candidates | Candidates not emitted by prototype | Parse errors |","|---|---:|---:|---:|---:|"]
    for r in output["repositories"]:
        lines.append(f"| {r['repository']} | {r['files_reviewed']} | {len(r['candidate_instances'])} | {len(r['prototype_missed_candidates'])} | {len(r['parse_errors'])} |")
    lines += ["","## Candidate instances","","| Repository | File | Line | Rule | Construct | Prototype emitted? |","|---|---|---:|---|---|---|"]
    for r in output["repositories"]:
        for c in r["candidate_instances"]:
            lines.append(f"| {r['repository']} | `{c['path']}` | {c['line']} | {c['rule']} | {c['construct']} | {'yes' if c['prototype_emitted_same_rule_line'] else '**no — inspect**'} |")
    lines += ["","## Limitations","","- This is a deterministic static screen, not a second human reviewer.","- Module-level aliases are resolved only when syntactically transparent. Function-local aliases, reassignment, control-flow, wrappers, reflection, dynamic imports, and interprocedural data flow are not resolved comprehensively.","- An AST candidate is not automatically a valid TP/FN; a reviewer must apply the operational definitions and inspect scope/context.","- The 30-file sample excludes files with any prototype finding and is not sufficient by itself for population-level recall.",""]
    (HERE/"AST_REVIEW.md").write_text("\n".join(lines))
    print(json.dumps({"files":sum(r["files_reviewed"] for r in output["repositories"]),"candidates":sum(len(r["candidate_instances"]) for r in output["repositories"]),"missed_candidates":sum(len(r["prototype_missed_candidates"]) for r in output["repositories"]),"parse_errors":sum(len(r["parse_errors"]) for r in output["repositories"])}))
if __name__=="__main__": main()
