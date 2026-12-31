"""Audit both angular momentum constraints and their moving subregion projections."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_passing_regions as calc
from bhsm.systems import field_exchange as fx

b=calc.b
TARGET=b.path("proper").with_name("field_exchange.json")
BASE="0717e8fd6afc8189edefe34974d550bacb046268"


def run():
    packed={}
    results={}
    hashes={}
    for n,k in ((16,50),(24,62)):
        s=calc.inputs(n)
        data,doc,digest=b.read(f"passing{k}",n)
        b.require(s.digest==doc["inputs_sha256_lf"],"matched occupied history and optical moments")
        b.require(tuple(tuple(x["key"]) for x in doc["results"])==fx.pr.KEYS,"angular ordering")
        hashes[str(n)]=digest
        vectors=fx.profiles(s,data)
        packed[f"profiles_{n}"]=np.stack([vectors[p] for p in fx.pr.KEYS])
        packed[f"zs_{n}"]=s.r.zs
        packed[f"launch_{n}"]=s.a
        rate=fx.sp.lapse(s.r.bg,s.fields)
        packed[f"rate_{n}"]=np.array([rate[p] for p in fx.pr.KEYS])
        output={}
        sharp=fx.regions(vectors)
        for style in ("sharp","power","bernstein"):
            regs,ctrl=(sharp,{}) if style=="sharp" else fx.smooth_regions(vectors,s,style)
            summary=fx.summarize(regs,s)
            output[style]=dict(regions=summary,windows=ctrl,signs=fx.proof(regs,s))
            for tag,vals in regs.items():
                packed[f"{style}_{tag}_{n}"]=np.stack([vals[p] for p in fx.pr.KEYS])
            whole=summary["whole"]["change"]
            print(n,style,whole[[0,1,2,9,10],0],flush=True)
        ref=output["sharp"]["regions"]
        stability={}
        for m,l in ((76,72),(96,56),(96,68)):
            rows=fx.summarize(fx.regions(vectors,m,l),s)
            stability[f"local_{m}_sky_{l}"]=np.max([abs(v["change"]-ref[tag]["change"])
                                                   for tag,v in rows.items()],axis=0)
        output["max_change_difference"]=stability
        em=fx.electromagnetic(s)
        em_rows={}
        for tag,parts in em.items():
            packed[f"maxwell_{tag}_{n}"]=np.stack([parts[p] for p in fx.tc.KEYS])
            row=fx.tc.assess(parts,s.r.zs,rate,s.a)["cases"]["16"]
            em_rows[tag]=dict(by_degree=row,
                    first=sum(row[j]["first"] for j in ("2","4")),
                    change=sum(row[j]["change"] for j in ("2","4")))
            b.require(np.max(abs(em_rows[tag]["change"][0]-ref[tag]["change"][1]))<1.e-20,
                      "independent Poynting reads")
        output["maxwell"]=em_rows
        results[str(n)]=output
    buf=BytesIO()
    np.savez_compressed(buf,**packed)
    raw=buf.getvalue()
    info=dict(checkpoint=BASE,inputs_sha256_lf=hashes,sha256=sha256(raw).hexdigest(),
              degree=4,fields=fx.NAMES,maxwell_fields=fx.EM_NAMES,maxwell_keys=fx.tc.KEYS,axes=["phi","psi"],keys=fx.pr.KEYS,
              launch_fraction=1/16,phase=[.4,-.7,1.],interval=2*np.pi,
              maxwell_impulses="integrated from the past before taking proper means",
              first="first proper mean minus stationary",change="second proper mean minus first",
              signs="coefficients through degree four, all nonzero mixtures through reference/16",
              caveats=["Angular shifts yield same-slice constraints. Edges are not time fluxes.",
                       "A sharp regional indicator exceeds the resolved shift space.",
                       "Retarded occupation, one active axis, no higher-order error bound."],
              results=results,formation_selected=False,stability_proved=False,
              physical_prediction=False,FULL_BHSM_COMPLETE=False)
    return raw,b.f.fc.ref.plain(info)


if __name__=="__main__":
    args=b.arguments(__doc__)
    for path,data in zip((TARGET.with_suffix(".npz"),TARGET),run(),strict=True):
        if args.write:
            path.write_bytes(data)
        raw=path.read_bytes()
        b.require((raw if path.suffix==".npz" else raw.replace(b"\r\n",b"\n"))==data,path.name)
        print("Verified",path.name)
