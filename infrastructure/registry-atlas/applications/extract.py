"""Extract declarations from local, pinned Python source text. Never import it."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def declarations(path, tree):
    if '/cli/' in path:
        for fn in tree.body:
            if not isinstance(fn, ast.FunctionDef) or fn.name not in ('register', '_build_parser'):
                continue
            prefix = 'openai '
            if '/_api/' in path:
                prefix += 'api '
            if path.endswith('fine_tunes.py'):
                prefix += 'tools '
            command = dict(symbol='openai', line=fn.lineno, flags=[])
            for call in sorted((x for x in ast.walk(fn) if isinstance(x, ast.Call)), key=lambda x: x.lineno):
                op = getattr(call.func, 'attr', '')
                if op == 'add_parser':
                    if command['flags'] or command['symbol'] != 'openai':
                        yield command
                    command = dict(symbol=prefix + ast.literal_eval(call.args[0]), line=call.lineno, flags=[])
                if op == 'add_argument':
                    command['flags'].append(dict(names=[ast.literal_eval(x) for x in call.args],
                        options={k.arg: ast.unparse(k.value) for k in call.keywords if k.arg != 'help'}))
            if command['flags'] or command['symbol'] != 'openai':
                yield command
        return
    module = path.removeprefix('src/')[:-3].replace('/', '.')
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and not node.name.startswith('_'):
            members = node.body
            prefix = module + '.' + node.name
        else:
            members = [node]
            prefix = module
        for fn in members:
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) or fn.name.startswith('_'):
                continue
            decorators = [ast.unparse(x) for x in fn.decorator_list]
            if any(x in ('property','cached_property') for x in decorators):
                continue
            yield dict(symbol=prefix+'.'+fn.name, line=fn.lineno, parameters=ast.unparse(fn.args),
                       returns=ast.unparse(fn.returns) if fn.returns else None,
                       asynchronous=isinstance(fn, ast.AsyncFunctionDef),
                       decorators=decorators, deprecated=True if any('deprecated' in x for x in decorators) else None)


def extract():
    for p in sorted((ROOT/'.cache').rglob('*.py')):
        owner, repo, rev, *parts = p.relative_to(ROOT/'.cache').parts
        path = '/'.join(parts)
        raw = p.read_bytes()
        name = {'anthropics':'anthropic'}.get(owner,owner)
        yield dict(app=name, url=f'https://github.com/{owner}/{repo}/blob/{rev}/{path}',
                   revision=rev, sha256=hashlib.sha256(raw).hexdigest(),
                   kind='cli' if '/cli/' in path else 'python',
                   declarations=list(declarations(path, ast.parse(raw))))

if __name__ == '__main__':
    data = list(extract())
    if len(data) != 41:
        raise SystemExit('Expected the 41 cached source files listed in sources.json')
    (ROOT/'sources.json').write_text(json.dumps(data, sort_keys=True, indent=1)+'\n')


def graphql():
    """Read the two root blocks in this specific Octokit SDL layout."""
    import re
    raw = (ROOT/'.cache/schema.graphql').read_bytes()
    if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest() != '3e5ad381828c20228e32be08461bb9ab86f39df4':
        raise ValueError('unrecognized SDL snapshot')
    s = re.sub(r'""".*?"""', lambda m: '\n'*m[0].count('\n'), raw.decode(), flags=re.S)
    rows = []
    for root in ('Query','Mutation'):
        block = re.search(r'^type '+root+r'\b[^\n]*\{\n(.*?)^}',s,re.S|re.M)
        for field in re.finditer(r'^  (\w+)(.*?)(?=^  \w|\Z)',block[1],re.M|re.S):
            decl = ' '.join(field[2].split())
            match = re.fullmatch(r'(\(.*?\))?\s*:\s*([\w!\[\]]+)(.*)',decl)
            if not match:
                raise ValueError(decl)
            rows.append(dict(symbol=root+'.'+field[1], parameters=match[1], returns=match[2],
                             deprecated='@deprecated' in match[3],
                             line=s.count('\n',0,block.start(1)+field.start())+1))
    return dict(app='github',kind='graphql',revision='35101cbbe5e9d8aaf38d8436a0d2db11c8e93c9e',
                url='https://github.com/octokit/graphql-schema/blob/35101cbbe5e9d8aaf38d8436a0d2db11c8e93c9e/schema.graphql',
                sha256=hashlib.sha256(raw).hexdigest(),declarations=rows)


if __name__ == '__main__':
    (ROOT/'graphql.json').write_text(json.dumps(graphql(),sort_keys=True,indent=1)+'\n')


def other_languages():
    """Strict single-line declaration patterns for the named source files only."""
    import re
    specs = [
        ('models.ts','openai','typescript','Models',r'^  (\w+)\(.*\): .+ \{$'),
        ('model.go','openai','go','ModelService',r'^func \(r \*ModelService\) ([A-Z]\w+)\(.*\) .+ \{$'),
        ('models.rb','openai','ruby','Models',r'^      def (retrieve|list|delete)\(.*\)$'),
        ('Zones.php','cloudflare','php','Zones',r'^    public function ([a-z]\w+)\(.*\): .+$'),
        ('User.php','github','php','User',r'^    public function ([a-z]\w+)\(.*\)$'),
        ('GHUser.java','github','java','GHUser',r'^    public [\w<>., ]+ (\w+)\(.*\)(?: throws [\w, ]+)? \{$'),
        ('UsersClient.cs','github','csharp','UsersClient',r'^        public Task<\w+> (\w+)\(.*\)$'),
        ('users.rs','github','rust','UserHandler',r'^    pub (?:async )?fn (\w+)\(.*\) -> .+ \{$'),
        ('User.js','github','javascript','User',r'^   ([a-z]\w+)\(.*\) \{$'),
    ]
    for name, app, language, obj, pattern in specs:
        p, = (ROOT/'.cache').rglob(name)
        owner, repo, revision, *parts = p.relative_to(ROOT/'.cache').parts
        raw = p.read_bytes()
        rows = []
        for number, line in enumerate(raw.decode().splitlines(),1):
            if language=='rust' and line.startswith("impl<'octo> ListUsersBuilder"):
                obj='ListUsersBuilder'
            m = re.fullmatch(pattern,line)
            if m and m[1]!='constructor':
                rows.append(dict(symbol=obj+'.'+m[1],line=number,signature=line.strip().removesuffix(' {'),
                                 deprecated=None))
        if not rows:
            raise ValueError(name)
        yield dict(app=app,kind=language,revision=revision,sha256=hashlib.sha256(raw).hexdigest(),
                   url=f'https://github.com/{owner}/{repo}/blob/{revision}/'+ '/'.join(parts),declarations=rows)


if __name__=='__main__':
    (ROOT/'languages.json').write_text(json.dumps(list(other_languages()),sort_keys=True,indent=1)+'\n')
