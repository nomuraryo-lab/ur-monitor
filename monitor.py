"""UR vacancy monitor. Fail closed when upstream schema is unknown."""
import json, re, urllib.request, urllib.parse, time
from datetime import datetime, timezone
API="https://chintai.r6.ur-net.go.jp/chintai/api/bukken/result/bukken_result/"
BASE="https://www.ur-net.go.jp/chintai/kanto/kanagawa/"
TARGETS={"131":{"サンスクエア川崎"},"132":{"かわさきテクノピア堀川町ハイツ","アーベインビオ川崎"},"134":{"アーバンハイツみぞのくち"}}
LIMIT=150000
def money(v):
    s=str(v).replace(",","").replace("円","").strip()
    if not re.fullmatch(r"[0-9]+",s): raise ValueError("Invalid price")
    return int(s)
def eligible(rooms):
    return [r for r in rooms if r["total"]<=LIMIT]
def parse(data,targets):
    if not isinstance(data,list) or not data: raise ValueError("Unexpected response; cannot confirm no vacancy")
    found=set()
    result=[]
    for d in data:
        name=re.sub(r"\s+","",str(d["danchiNm"]))
        if name not in targets: continue
        found.add(name)
        count=int(d["roomCount"])
        rooms=d.get("room") or []
        if count!=len(rooms): raise ValueError("Incomplete room list: "+name)
        for r in rooms:
            number=" ".join(str(r.get(k) or "").strip() for k in ("roomNmMain","roomNmSub")).strip()
            if not number: raise ValueError("Missing room number")
            rent=money(r.get("rent") or r.get("rent_normal"))
            fee=money(r.get("commonfee"))
            if rent<=0: raise ValueError("Invalid rent")
            result.append({"id":name+"/"+number,"name":name,"room":number,"rent":rent,"fee":fee,"total":rent+fee,"type":r.get("type"),"area":r.get("floorspace"),"floor":r.get("floor")})
    if found!=targets: raise ValueError("Missing complexes: "+repr(targets-found))
    return result
def fetch(area):
    body=urllib.parse.urlencode({"mode":"area","skcs":area,"block":"kanto","tdfk":"14","rireki_tdfk":"14","orderByField":"0","pageSize":"100","pageIndex":"0","shisya":"","danchi":"","shikibetu":"","pageIndexRoom":"0","sp":""}).encode()
    req=urllib.request.Request(API,data=body,headers={"Accept":"application/json","Content-Type":"application/x-www-form-urlencoded; charset=UTF-8","User-Agent":"UR-vacancy-monitor/1.0","Origin":"https://www.ur-net.go.jp","Referer":BASE+"area/"+area+".html","X-Requested-With":"XMLHttpRequest","Cache-Control":"no-cache"})
    with urllib.request.urlopen(req,timeout=25) as response:
        if int(response.headers.get("Age","0"))>300: raise ValueError("Stale API response")
        data=json.load(response)
        print("Area",area,"response type",type(data).__name__, "first keys",list(data[0]) if isinstance(data,list) and data and isinstance(data[0],dict) else list(data) if isinstance(data,dict) else None,flush=True)
        return data
def main():
    rooms=[]
    for area,targets in TARGETS.items():
        rows=parse(fetch(area),targets)
        for row in rows: row["source"]=BASE+"area/"+area+".html"
        rooms.extend(rows)
        print("Validated",area,"rooms",len(rows),flush=True)
        time.sleep(1)
    selected=eligible(rooms)
    result={"checked_at":datetime.now(timezone.utc).isoformat(),"all_rooms":len(rooms),"matches":selected}
    print(json.dumps(result,ensure_ascii=False,indent=2))
    with open("current.json","w",encoding="utf-8") as f: json.dump(result,f,ensure_ascii=False,indent=2)
if __name__=="__main__": main()
