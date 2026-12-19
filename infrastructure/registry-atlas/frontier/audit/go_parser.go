package main
import("archive/zip";"encoding/json";"fmt";"go/ast";"go/parser";"go/token";"io";"os";"path/filepath";"sort";"strings")
type Symbol struct {Path string `json:"path"`; Name string `json:"name"`; Kind string `json:"kind"`; Receiver string `json:"receiver,omitempty"`}
type Result struct {Files int `json:"files"`; ParseFailures int `json:"parse_failures"`; Symbols []Symbol `json:"symbols"`}
func main(){
 if len(os.Args)!=2 {os.Exit(2)}
 z,e:=zip.OpenReader(os.Args[1]);if e!=nil{panic(e)};defer z.Close()
 result:=Result{Symbols:[]Symbol{}}
 for _,f:=range z.File {p:=f.Name;if !strings.HasSuffix(p,".go")||strings.HasSuffix(p,"_test.go")||strings.Contains(p,"/vendor/")||f.UncompressedSize64>2000000{continue}
  result.Files++;r,e:=f.Open();if e!=nil{result.ParseFailures++;continue};data,e:=io.ReadAll(io.LimitReader(r,2000001));r.Close();if e!=nil||len(data)>2000000{result.ParseFailures++;continue}
  a,e:=parser.ParseFile(token.NewFileSet(),p,data,parser.SkipObjectResolution);if e!=nil{result.ParseFailures++;continue}
  for _,d:=range a.Decls{switch v:=d.(type){
  case *ast.FuncDecl:
   if !ast.IsExported(v.Name.Name){continue};s:=Symbol{Path:p,Name:v.Name.Name,Kind:"function"};if v.Recv!=nil {s.Kind="method";if len(v.Recv.List)>0 {switch t:=v.Recv.List[0].Type.(type){case *ast.Ident:s.Receiver=t.Name;case *ast.StarExpr:if i,ok:=t.X.(*ast.Ident);ok{s.Receiver=i.Name}}}};result.Symbols=append(result.Symbols,s)
  case *ast.GenDecl:
   if v.Tok!=token.TYPE{continue};for _,sp:=range v.Specs{if x,ok:=sp.(*ast.TypeSpec);ok&&ast.IsExported(x.Name.Name){kind:="type";if _,ok:=x.Type.(*ast.InterfaceType);ok{kind="interface"};result.Symbols=append(result.Symbols,Symbol{Path:p,Name:x.Name.Name,Kind:kind})}}
  }}
 }
 sort.Slice(result.Symbols,func(i,j int)bool{a,b:=result.Symbols[i],result.Symbols[j];return fmt.Sprint(a.Path,a.Receiver,a.Name,a.Kind)<fmt.Sprint(b.Path,b.Receiver,b.Name,b.Kind)})
 _=filepath.Separator;json.NewEncoder(os.Stdout).Encode(result)
}
