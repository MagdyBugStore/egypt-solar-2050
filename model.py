# نموذج حسابي بسيط. كل الأرقام تقدير مش توقع. "ND" = غير موثق (افتراض من بلال).
import json
AREA=1_002_000          # km2, مساحة مصر (ND: رقم معروف، مش من مصدر في البحث ده)
SHARE=0.10
dens={"low":25,"mid":40,"high":60}   # MW/km2 (25 MW/km2 = 40 km2/GW من wecanfigurethisout.org؛ باقي الأرقام ND)
yld={"low":1900,"mid":2100,"high":2300}  # kWh/kWp/yr (ND)
land=AREA*SHARE
full={k:land*d/1000 for k,d in dens.items()}   # GW
tiers={"A":200,"B":800,"C":2500,"D":4000}
def crf(r,n): return r/(1-(1+r)**-n)
cases={
 "pess":dict(pv=700,st_kwh_kw=2.5,st_cost=150,grid=140,om=10,wacc=0.10,y=1900),
 "mid": dict(pv=550,st_kwh_kw=1.5,st_cost=120,grid=100,om=8, wacc=0.08,y=2100),
 "opt": dict(pv=450,st_kwh_kw=1.0,st_cost=90, grid=70, om=6, wacc=0.07,y=2300)}
out={"land_km2":land,"full_GW":full,"tiers":{}}
for t,gw in tiers.items():
    r={"GW":gw,"km2_mid":gw*1000/dens["mid"],"pct_of_egypt":gw*1000/dens["mid"]/AREA*100,
       "TWh":{c:gw*v["y"]/1000 for c,v in cases.items()},
       "GW_per_year_20y":gw/20,"share_of_global_1200GW":gw/20/1200*100}
    for c,v in cases.items():
        pv=gw*v["pv"]/1000; st=gw*v["st_kwh_kw"]*v["st_cost"]/1000; gr=gw*v["grid"]/1000
        ann=pv*crf(v["wacc"],30)+st*crf(v["wacc"],15)+gr*crf(v["wacc"],40)+gw*v["om"]/1000
        r[c]=dict(pv=pv,storage=st,grid=gr,capex=pv+st+gr,annual=ann,
                  cents_kwh=ann/(gw*v["y"]/1000)*100)
    out["tiers"][t]=r
# مسارات سعر اللوح (سنت/وات) ND ما لم يُذكر
paths={
 "import":dict(low=9.0,mid=10.0,high=12.0),
 "local_module_import_cells":dict(low=8.8,mid=10.0,high=11.5),
 "local_cell_module":dict(low=8.8,mid=10.2,high=12.0),
 "integrated_polysilicon_to_module":dict(low=8.6,mid=10.4,high=12.5)}
out["paths_cents_per_W"]=paths
# صافي العملة الصعبة سنويا 2046-2050 (مليار $، أسعار 2025) للمستوى B
ref={"pess":(640,24.9,27,16),"mid":(430,16.1,37,32),"opt":(297,10.5,45,48)}  # capex مرجعي، واردات جديدة، وفر، صادرات جديدة (من تقارير سابقة)
fx={}
for c in ("pess","mid","opt"):
    cap=out["tiers"]["B"][c]["capex"]; rc,ni,sv,ex=ref[c]
    new_imp=ni*cap/rc; interest=0.5*cap*0.06
    net=sv+ex-new_imp-interest
    fx[c]=dict(capex=cap,savings=sv,exports=ex,new_imports=new_imp,interest=interest,net=net,
               payback_years=cap/(sv+ex))
out["fx_B"]=fx
json.dump(out,open("data/model.json","w"),ensure_ascii=False,indent=1)
if __name__=="__main__":
    print(json.dumps(out,ensure_ascii=False,indent=1)[:3500])
