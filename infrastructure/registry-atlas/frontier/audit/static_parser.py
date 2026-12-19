"""Source-only declaration candidates using tree-sitter; never imports upstream code."""
from __future__ import annotations
import importlib,collections,re
from tree_sitter import Language,Parser
LANGS={'.go':('go','tree_sitter_go'),'.rs':('rust','tree_sitter_rust'),'.java':('java','tree_sitter_java'),'.cs':('csharp','tree_sitter_c_sharp'),'.rb':('ruby','tree_sitter_ruby'),'.py':('python','tree_sitter_python'),'.ts':('typescript','tree_sitter_typescript')}
TYPE={
'go':{'function_declaration':'function','method_declaration':'method','type_spec':'type'},
'rust':{'function_item':'function','struct_item':'struct','enum_item':'enum','trait_item':'trait','type_item':'type','const_item':'constant'},
'java':{'method_declaration':'method','constructor_declaration':'constructor','class_declaration':'class','interface_declaration':'interface','enum_declaration':'enum','record_declaration':'record'},
'csharp':{'method_declaration':'method','constructor_declaration':'constructor','class_declaration':'class','interface_declaration':'interface','struct_declaration':'struct','enum_declaration':'enum','record_declaration':'record','property_declaration':'property'},
'ruby':{'method':'method','singleton_method':'method','class':'class','module':'module'},
'python':{'function_definition':'function','class_definition':'class'},
'typescript':{'function_declaration':'function','class_declaration':'class','interface_declaration':'interface','type_alias_declaration':'type','method_definition':'method','enum_declaration':'enum'}
}
def scan(files, languages=None):
 results=[]; stats=collections.defaultdict(lambda: {'files':0,'syntax_error_files':0,'declarations':0})
 parsers={}
 for path,raw in files:
  ext='.'+path.rsplit('.',1)[-1]
  if ext not in LANGS:continue
  language,module=LANGS[ext]
  if languages and language not in languages:continue
  if any(x in path.lower().split('/') for x in ('vendor','node_modules','test','tests','__tests__','target','spec','fixtures')) or path.endswith('_test.go'):continue
  if language not in parsers:
   mod=importlib.import_module(module);factory=mod.language_typescript if language=='typescript' else mod.language
   parsers[language]=Parser(Language(factory()))
  tree=parsers[language].parse(raw); st=stats[language];st['files']+=1
  if tree.root_node.has_error:st['syntax_error_files']+=1
  stack=[tree.root_node]
  while stack:
   n=stack.pop();kind=TYPE[language].get(n.type)
   if kind:
    name=n.child_by_field_name('name')
    if name is not None:
     label=raw[name.start_byte:name.end_byte].decode('utf-8',errors='replace')
     if len(label)<=200 and label and re.fullmatch(r'[\w:$!?=<>.\-]+',label):
      lead=raw[n.start_byte:min(name.start_byte,n.start_byte+512)].decode('utf-8',errors='replace')
      public=None
      if language=='go':public=label[0].isupper()
      elif language=='rust':public=bool(re.search(r'\bpub\b',lead))
      elif language in ('java','csharp'):public=bool(re.search(r'\bpublic\b',lead))
      elif language=='python':public=not label.startswith('_')
      # Ruby's visibility and TypeScript's exports depend on context; do not claim public.
      if public is not False:
       results.append([path,language,kind,label,n.start_point.row+1,'explicit-public' if public else 'visibility-not-resolved']);st['declarations']+=1
   stack.extend(reversed(n.named_children))
 return results,dict(stats)
